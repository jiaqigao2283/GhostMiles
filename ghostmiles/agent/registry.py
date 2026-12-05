"""Local transactional memory for workflow jobs and immutable-by-key tool receipts."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
from uuid import uuid4

from .contracts import ResearchError
from .tools import canonical, digest

SCHEMA = """
CREATE TABLE IF NOT EXISTS receipt(
 id TEXT PRIMARY KEY, created TEXT NOT NULL, key_json TEXT NOT NULL,
 output_json TEXT NOT NULL, output_sha TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS job(
 id TEXT PRIMARY KEY, created TEXT NOT NULL, question TEXT NOT NULL,
 status TEXT NOT NULL, canceled INTEGER NOT NULL DEFAULT 0,
 report_json TEXT
);
CREATE TABLE IF NOT EXISTS event(
 job TEXT NOT NULL REFERENCES job(id), sequence INTEGER NOT NULL,
 created TEXT NOT NULL, state TEXT NOT NULL, payload TEXT NOT NULL,
 PRIMARY KEY(job,sequence)
);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Registry:
    """The caller configures the workspace once. Prompts never select a path."""

    def __init__(self,path: Path):
        self.path=path
        path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def connect(self):
        # Connection as a context manager alone commits but does not close.
        class Connection(sqlite3.Connection):
            def __exit__(self,*args):
                try:
                    return super().__exit__(*args)
                finally:
                    self.close()
        conn=sqlite3.connect(self.path,timeout=10,factory=Connection)
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def submit(self,question: str, *, web_kind: str | None = None) -> str:
        if not isinstance(question,str) or not 3<=len(question.strip())<=750 or "\x00" in question:
            raise ResearchError("Provide a valid research question of 3–750 characters")
        if re.search(r"(?i)\b(?:sk-[a-z0-9_-]{16,}|gh[pousr]_[a-z0-9]{20,})\b",question):
            raise ResearchError("Remove credential-like text before submitting the research question")
        jid=uuid4().hex
        with self.connect() as conn:
            conn.execute("INSERT INTO job(id,created,question,status) VALUES(?,?,?,?)",
                         (jid,now(),question,"queued"))
            if web_kind is not None:
                conn.execute("INSERT INTO event VALUES(?,1,?,'queued',?)",
                             (jid, now(), canonical({"kind": web_kind})))
        return jid

    def recover_web_jobs(self) -> list[str]:
        """Finalize abandoned web jobs while the caller holds the web worker lock."""
        with self.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            rows = conn.execute(
                """SELECT job.id, job.canceled FROM job JOIN event
                   ON event.job=job.id AND event.sequence=1 AND event.state='queued'
                   WHERE job.status IN ('queued','running')"""
            ).fetchall()
            for jid, canceled in rows:
                status = "canceled" if canceled else "incomplete"
                report = {"status": status, "error": "The local web worker stopped. Submit the study again."}
                conn.execute("UPDATE job SET status=?,report_json=? WHERE id=?",
                             (status, canonical(report), jid))
                conn.execute(
                    """INSERT INTO event SELECT ?,MAX(sequence)+1,?,'terminal',?
                       FROM event WHERE job=?""",
                    (jid, now(), canonical({"status": status, "reason": "worker_restarted"}), jid),
                )
        return [jid for jid, _ in rows]

    def inspect(self,jid: str) -> dict:
        _id(jid,32)
        with self.connect() as conn:
            row=conn.execute("SELECT created,question,status,canceled,report_json FROM job WHERE id=?",(jid,)).fetchone()
        if row is None:
            raise ResearchError("Unknown research job")
        return {"id":jid,"created":row[0],"question":row[1],"status":row[2],
                "cancel_requested":bool(row[3]),"report":json.loads(row[4]) if row[4] else None}

    def begin(self,jid: str) -> bool:
        _id(jid,32)
        with self.connect() as conn:
            return conn.execute("UPDATE job SET status='running' WHERE id=? AND status='queued'",
                                (jid,)).rowcount==1

    def event(self,jid: str,state: str,payload: dict) -> None:
        with self.connect() as conn:
            conn.execute("""INSERT INTO event(job,sequence,created,state,payload)
                            SELECT ?,COALESCE(max(sequence),0)+1,?,?,? FROM event WHERE job=?""",
                         (jid,now(),state,canonical(payload),jid))

    def events(self,jid: str) -> list[dict]:
        self.inspect(jid)
        with self.connect() as conn:
            rows=conn.execute("""SELECT sequence,created,state,payload FROM event
                                 WHERE job=? ORDER BY sequence""",(jid,)).fetchall()
        return [{"sequence":i,"created":created,"state":state,"payload":json.loads(val)} for i,created,state,val in rows]

    def cancel(self,jid: str) -> bool:
        _id(jid,32)
        with self.connect() as conn:
            return conn.execute("UPDATE job SET canceled=1 WHERE id=? AND status IN ('queued','running')",
                                (jid,)).rowcount==1

    def finish(self,jid: str,status: str,report: dict) -> str:
        with self.connect() as conn:
            # Serialize finalization against a cancellation from another process.
            conn.execute("BEGIN IMMEDIATE")
            canceled=conn.execute("SELECT canceled FROM job WHERE id=?",(jid,)).fetchone()[0]
            if canceled and status=="completed":
                status="canceled"
                report=dict(report,status=status,decision="Canceled before finalization",claims=[],
                            recommendations=["Review the task status before using the findings."])
            conn.execute("UPDATE job SET status=?,report_json=? WHERE id=?",(status,canonical(report),jid))
        return status

    def recent(self,limit: int=15) -> list[dict]:
        if type(limit) is not int or not 1<=limit<=50:
            raise ResearchError("History limits must be between 1 and 50")
        with self.connect() as conn:
            rows=conn.execute("SELECT id,created,question,status FROM job ORDER BY created DESC LIMIT ?",(limit,)).fetchall()
        return [dict(zip(("id","created","question","status"),r)) for r in rows]

    def browse(self, *, query: str, status: str, offset: int, order: str) -> dict:
        """Return a bounded, deterministic page without exposing result payloads."""
        if not 0 <= offset <= 10_000 or len(query) > 150 or order not in {"newest", "oldest"}:
            raise ResearchError("Invalid experiment registry filter")
        direction = "DESC" if order == "newest" else "ASC"
        with self.connect() as conn:
            rows = conn.execute(
                f"""SELECT id,created,question,status FROM job
                    WHERE (?='' OR status=?) AND instr(lower(question || ' ' || id),lower(?))>0
                    ORDER BY created {direction},id {direction} LIMIT 16 OFFSET ?""",
                (status, status, query, offset),
            ).fetchall()
        return {"jobs": [dict(zip(("id","created","question","status"), row)) for row in rows[:15]],
                "offset": offset, "has_next": len(rows) > 15}

    def receipt(self,rid: str) -> dict | None:
        _id(rid,64)
        with self.connect() as conn:
            row=conn.execute("SELECT key_json,output_json,output_sha,created FROM receipt WHERE id=?",(rid,)).fetchone()
        if not row:
            return None
        key,output=json.loads(row[0]),json.loads(row[1])
        if digest(key)!=rid or digest(output)!=row[2]:
            raise ResearchError("Cached evidence failed its integrity check")
        return {"id":rid,"key":key,"output":output,"output_sha256":row[2],"created":row[3]}

    def put(self,key: dict,output: dict) -> dict:
        rid=digest(key)
        with self.connect() as conn:
            conn.execute("INSERT OR IGNORE INTO receipt VALUES(?,?,?,?,?)",
                         (rid,now(),canonical(key),canonical(output),digest(output)))
        stored=self.receipt(rid)
        if stored["output_sha256"]!=digest(output):
            raise ResearchError("Repeated execution disagreed with the persisted evidence")
        return stored


def _id(value: str,length: int) -> None:
    if not isinstance(value,str) or not re.fullmatch(f"[0-9a-f]{{{length}}}",value):
        raise ResearchError("Malformed local identifier")
