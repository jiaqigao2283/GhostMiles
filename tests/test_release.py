"""Release gates for recovery, worker isolation, and HTTP readiness."""
import contextlib
import http.client
import json
from pathlib import Path
import tempfile
import subprocess
import sys
from threading import Event, Thread
import unittest

from ghostmiles.agent.registry import Registry
from ghostmiles.ingest import ROOT
from ghostmiles.web.__main__ import make_server
from ghostmiles.web.service import Platform, QueueFull


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "data/derived")
        self.addCleanup(self.temp.cleanup)
        self.registry = Registry(Path(self.temp.name) / "research.sqlite")

    def test_recovery_leaves_cli_and_completed_records(self):
        cli = self.registry.submit("CLI research")
        self.registry.begin(cli)
        interrupted = self.registry.submit("Interrupted research", web_kind="agent")
        self.registry.begin(interrupted)
        canceled = self.registry.submit("Canceled research", web_kind="playback")
        self.registry.cancel(canceled)
        done = self.registry.submit("Completed research", web_kind="experiment")
        self.registry.finish(done, "completed", {"status": "completed"})
        platform = Platform(self.registry)
        self.addCleanup(platform.close)
        self.assertEqual(self.registry.inspect(interrupted)["status"], "incomplete")
        self.assertEqual(self.registry.inspect(canceled)["status"], "canceled")
        self.assertEqual(self.registry.inspect(done)["status"], "completed")
        self.assertEqual(self.registry.inspect(cli)["status"], "running")
        self.assertEqual(self.registry.events(interrupted)[-1]["payload"]["reason"], "worker_restarted")
        with self.assertRaisesRegex(RuntimeError, "Another GhostMiles web worker"):
            Platform(self.registry)

    def test_recovery_after_worker_process_exit(self):
        program = """
import os
from pathlib import Path
import sys
from ghostmiles.agent.registry import Registry
from ghostmiles.web.service import Platform

registry = Registry(Path(sys.argv[1]))
platform = Platform(registry)
jid = registry.submit("Crash recovery rehearsal", web_kind="agent")
assert registry.begin(jid)
print(jid, flush=True)
os._exit(75)
"""
        child = subprocess.run([sys.executable, "-c", program, str(self.registry.path)],
                               cwd=ROOT, capture_output=True, text=True, timeout=15)
        self.assertEqual(child.returncode, 75, child.stderr)
        jid = child.stdout.strip()
        self.assertEqual(self.registry.inspect(jid)["status"], "running")
        platform = Platform(self.registry)
        self.addCleanup(platform.close)
        self.assertEqual(self.registry.inspect(jid)["status"], "incomplete")

    def test_queue_limit_queued_cancellation_and_worker_error(self):
        platform = Platform(self.registry)
        entered, release = Event(), Event()
        executed = []

        def job(jid):
            entered.set()
            release.wait(4)
            executed.append(jid)
            raise RuntimeError("Internal worker failure")

        platform.agent.execute = job
        try:
            first = platform.enqueue("agent", {"question": "first"})["id"]
            self.assertTrue(entered.wait(2))
            canceled = [platform.enqueue("agent", {"question": f"queued {n}"})["id"] for n in range(3)]
            for jid in canceled:
                self.assertTrue(self.registry.cancel(jid))
            with self.assertRaises(QueueFull):
                platform.enqueue("agent", {"question": "over limit"})
        finally:
            release.set()
            platform.close()
        self.assertEqual(executed, [first])
        self.assertEqual(self.registry.inspect(first)["status"], "failed")
        self.assertTrue(all(self.registry.inspect(jid)["status"] == "canceled" for jid in canceled))

    def test_http_framing_origin_and_readiness(self):
        platform = Platform(self.registry)
        self.addCleanup(platform.close)
        server = make_server(0, platform)
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(server.server_close)
        self.addCleanup(worker.join, 2)
        self.addCleanup(server.shutdown)
        port = server.server_port

        def request(path, body=None, headers=None):
            with contextlib.closing(http.client.HTTPConnection("127.0.0.1", port, timeout=3)) as conn:
                conn.request("GET" if body is None else "POST", path, body,
                             {"Content-Type": "application/json"} | (headers or {}))
                reply = conn.getresponse()
                return reply.status, json.loads(reply.read())

        endpoint = "/api/v1/playback"
        self.assertEqual(request(endpoint, '{"mile_cost": NaN}')[0], 422)
        self.assertEqual(request(endpoint, '{"hours":6,"hours":24}')[0], 422)
        self.assertEqual(request("/api/v1/agent", r'{"question":"test \ud800"}')[0], 422)
        self.assertEqual(request(endpoint, '{}', {"Transfer-Encoding": "chunked"})[0], 400)
        self.assertEqual(request(endpoint, '{}', {"Origin": f"http://localhost:{port}"})[0], 403)
        self.assertEqual(request("/api/v1/health?" + "x"*2048)[0], 414)
        self.assertEqual(request("/api/v1/readiness"), (200, {"ready": True, "missing": []}))
        platform.tools.db = self.registry.path.with_name("missing.sqlite")
        self.assertEqual(request("/api/v1/readiness"), (503, {"ready": False, "missing": ["analytical_db"]}))
