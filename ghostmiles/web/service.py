"""Bounded local job scheduling and persistence shared with the agent registry."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from fcntl import LOCK_EX, LOCK_NB, flock
import logging
from threading import BoundedSemaphore
from time import monotonic

from ghostmiles.agent.contracts import Canceled, ResearchError, SimulationInput
from ghostmiles.agent.planning import RulesProvider, build
from ghostmiles.agent.registry import Registry
from ghostmiles.agent.service import Service
from ghostmiles.agent.tools import Budget, ResearchTools, digest
from ghostmiles.ingest import ROOT

from .playback import PlaybackRequest, play


class QueueFull(ResearchError):
    """Local worker queue is at its configured capacity."""


class Platform:
    def __init__(self, registry=None):
        self.registry=registry or Registry(ROOT/"data/derived/phase5/registry.sqlite")
        self.tools=ResearchTools()
        self.agent=Service(self.registry,self.tools)
        self.slots=BoundedSemaphore(4)
        self.worker_lock = self.registry.path.with_suffix(".web.lock").open("a")
        try:
            flock(self.worker_lock, LOCK_EX | LOCK_NB)
            self.registry.recover_web_jobs()
            self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="ghostmiles")
        except BlockingIOError as exc:
            self.worker_lock.close()
            raise RuntimeError("Another GhostMiles web worker is using this registry.") from exc
        except Exception:
            self.worker_lock.close()
            raise

    def close(self):
        try:
            self.pool.shutdown(wait=True, cancel_futures=False)
        finally:
            self.worker_lock.close()

    def plan(self, question):
        interpretation=RulesProvider().interpret(question)
        return asdict(build(question,interpretation))

    def enqueue(self, kind, data):
        if not isinstance(data,dict):
            raise ResearchError("Expected a JSON object")
        if kind=="agent":
            if set(data)!={"question"}:
                raise ResearchError("Supply one research question")
            label=data["question"]
            target=self.agent.execute
        elif kind=="playback":
            request=PlaybackRequest(**data)
            label=f"Simulation · {request.policy} · seed {request.seed}"
            target=lambda jid:self.run_custom(jid,kind,asdict(request))
        elif kind=="experiment":
            request=SimulationInput(**data)
            if len(request.policies)*len(request.seeds)>96:
                raise ResearchError("Experiment would exceed 96 policy-days")
            label=f"Experiment · {request.case} · {len(request.seeds)} paired days"
            target=lambda jid:self.run_custom(jid,kind,asdict(request))
        else:
            raise ResearchError("Unrecognized job type")
        if not self.slots.acquire(blocking=False):
            raise QueueFull("Local research queue is full")
        try:
            jid = self.registry.submit(label, web_kind=kind)
            future = self.pool.submit(self.run_job, target, jid)
            future.add_done_callback(lambda _:self.slots.release())
        except Exception:
            self.slots.release()
            raise
        return {"id":jid,"status":"queued","kind":kind}

    def run_job(self, target, jid):
        """Surface unexpected worker exceptions instead of retaining a running job."""
        try:
            if self.registry.inspect(jid)["cancel_requested"]:
                status = self.registry.finish(jid, "canceled", {
                    "status": "canceled", "error": "Canceled before execution.",
                })
                self.registry.event(jid, "terminal", {"status": status})
                return
            target(jid)
        except Exception:
            logging.error("GhostMiles worker failed for job %s", jid)
            if self.registry.inspect(jid)["status"] in {"queued", "running"}:
                status = self.registry.finish(jid, "failed", {
                    "status": "failed", "error": "The local worker failed unexpectedly.",
                })
                self.registry.event(jid, "terminal", {"status": status})

    def run_custom(self,jid,kind,raw):
        if not self.registry.begin(jid):
            return
        def event(state,**payload):
            self.registry.event(jid,state,payload)
        report={"schema_version":1,"kind":kind,"input":raw}
        status="completed"
        budget=Budget(96,1,monotonic()+75,lambda:self.registry.inspect(jid)["cancel_requested"],
                      lambda n,total:event("cohort_finished",completed=n,total=total))
        try:
            event("tool_started",tool=kind)
            if kind=="experiment":
                receipt,reused=self.agent.run_tool("simulate",raw,budget)
            else:
                budget.step()
                source=self.tools.provenance("simulate",{})
                key={"schema_version":1,"tool":"web_playback","arguments":raw,"source":source}
                receipt=self.registry.receipt(digest(key))
                reused=receipt is not None
                if not receipt:
                    output=play(self.tools,PlaybackRequest(**raw),budget)
                    if source!=self.tools.provenance("simulate",{}):
                        raise ResearchError("Simulation inputs changed during execution")
                    receipt=self.registry.put(key,output)
            budget.check()
            report|={"receipt":receipt["id"],"output_sha256":receipt["output_sha256"]}
            event("tool_finished",tool=kind,receipt=receipt["id"],cached=reused)
        except Canceled as exc:
            status="canceled"
            report["error"]=str(exc)
        except (ResearchError,FileNotFoundError) as exc:
            status="incomplete"
            report["error"]=str(exc) if isinstance(exc,ResearchError) else "Pinned research inputs are missing."
        except Exception as exc:
            event("internal_failure",category=type(exc).__name__)
            status="failed"
            report["error"]="Local simulation failed. Review the structured trace."
        report["status"]=status
        event("terminal",status=self.registry.finish(jid,status,report))
