"""Exercise the actual loopback HTTP server with an isolated registry."""
import gzip
import http.client
import json
from pathlib import Path
import tempfile
from threading import Thread
from time import monotonic, sleep
import unittest

from ghostmiles.agent.registry import Registry
from ghostmiles.ingest import ROOT
from ghostmiles.web.__main__ import make_server
from ghostmiles.web.service import Platform


class WebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(dir=ROOT / "data/derived")
        cls.platform = Platform(Registry(Path(cls.temp.name) / "registry.sqlite"))
        cls.server = make_server(0, cls.platform)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()
        cls.platform.close()
        cls.temp.cleanup()

    def request(self, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port)
        try:
            connection.request("POST" if body is not None else "GET", path,
                               json.dumps(body) if body is not None else None,
                               {"Content-Type": "application/json"} | (headers or {}))
            response = connection.getresponse()
            raw = response.read()
            if response.headers["Content-Type"].startswith("application/json"):
                raw = json.loads(raw)
            return response.status, raw
        finally:
            connection.close()

    def wait_job(self, jid):
        deadline = monotonic() + 45
        while monotonic() < deadline:
            status, result = self.request("/api/v1/jobs/" + jid)
            self.assertEqual(status, 200)
            if result["status"] not in {"queued", "running"}:
                return result
            sleep(.025)
        self.fail("Job did not reach a terminal state")

    def test_history_and_csv(self):
        code, history = self.request("/api/v1/history")
        self.assertEqual(code, 200)
        self.assertEqual(history["summary"]["completed_trips"], 22_686_943)
        self.assertAlmostEqual(history["summary"]["empty_share"], .446011773667)
        query = "?grain=quarter&start=2025-01&end=2025-03"
        self.assertEqual(len(self.request("/api/v1/history"+query)[1]["series"]), 1)
        csv_header = self.request("/api/v1/history.csv"+query)[1].splitlines()[0]
        self.assertEqual(csv_header,
                         b"period,completed_trips,total_miles,occupied_miles,empty_miles,empty_share,empty_per_trip")

    def test_v11_mileage_components_and_geography(self):
        status, result = self.request("/api/v1/history")
        self.assertEqual(status, 200)
        for period in result["series"]:
            self.assertAlmostEqual(period["pre_request_miles"] + period["pickup_miles"], period["empty_miles"])
            self.assertAlmostEqual(period["occupied_miles"] + period["empty_miles"], period["total_miles"])
        self.assertEqual(len(result["county_reference"]["counties"]), 58)
        self.assertEqual(result["county_reference"]["counties"]["06037"]["name"], "Los Angeles County")

    def test_v11_registry_pages_and_filters(self):
        for number in range(17):
            self.platform.registry.submit(f"Pagination fixture {number:02d}")
        status, first = self.request("/api/v1/jobs/history?q=Pagination&status=queued&order=oldest")
        self.assertEqual(status, 200)
        self.assertEqual(len(first["jobs"]), 15)
        self.assertTrue(first["has_next"])
        status, second = self.request("/api/v1/jobs/history?q=Pagination&status=queued&order=oldest&offset=15")
        self.assertEqual(status, 200)
        self.assertEqual(len(second["jobs"]), 2)
        self.assertFalse(second["has_next"])
        self.assertFalse({j["id"] for j in first["jobs"]} & {j["id"] for j in second["jobs"]})
        self.assertEqual(self.request("/api/v1/jobs/history?offset=-1")[0], 422)

    def test_local_geographic_streets(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            connection.request("GET", "/api/v1/geography/west-la")
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            self.assertEqual(response.getheader("Content-Encoding"), "gzip")
            self.assertEqual(response.getheader("X-Content-Type-Options"), "nosniff")
            roads = json.loads(gzip.decompress(response.read()))
        finally:
            connection.close()
        self.assertGreater(len(roads), 5000)
        freeway = [row for row in roads if row[0] == 3 and row[1] == "I- 405"]
        self.assertTrue(freeway)
        self.assertTrue(any(34.043 < lat < 34.046 and -118.446 < lon < -118.442
                            for _, _, path in freeway for lat, lon in path))
        self.assertEqual(self.request("/api/v1/geography/unauthorized")[0], 404)

    def test_editorial_metrics_and_proposed_geography(self):
        code, payload = self.request("/api/v1/overview")
        self.assertEqual(code, 200)
        self.assertEqual(payload["filed_trip_records"], 23_872_536)
        self.assertEqual(payload["history"]["summary"]["completed_trips"], 22_686_943)
        self.assertAlmostEqual(payload["history"]["summary"]["total_miles"], 154_506_949.97)
        code, scope = self.request("/editorial/scope.json")
        self.assertEqual(code, 200)
        self.assertEqual(scope["center"], [34.071, -118.445])
        self.assertEqual(scope["radius_miles"], 8)
        self.assertAlmostEqual(scope["theoretical_area_sq_miles"], 201.06192983)
        self.assertEqual(len(scope["ring"]), 180)
        self.assertAlmostEqual(max(z["distance_miles"] for z in scope["zones"]), 4.327, places=3)
        points = self.request("/api/v1/geography/zones")[1]["zones"]
        self.assertEqual([{k: v for k, v in z.items() if k != "distance_miles"} for z in scope["zones"]], points)
        # The street extract has substantially less reach at the cardinal headings.
        south, west = scope["street_bounds"][0]
        north, east = scope["street_bounds"][1]
        self.assertLess(min(lat for lat, _ in scope["ring"]), south)
        self.assertGreater(max(lat for lat, _ in scope["ring"]), north)
        self.assertLess(min(lon for _, lon in scope["ring"]), west)
        self.assertGreater(max(lon for _, lon in scope["ring"]), east)

    def test_boundary(self):
        self.assertEqual(self.request("/api/v1/health", headers={"Host": "elsewhere.example"})[0], 403)
        self.assertEqual(self.request("/api/v1/agent", {}, {"Origin": "https://example.com"})[0], 403)
        self.assertEqual(self.request("/api/v1/history?sql=select")[0], 422)
        self.assertGreaterEqual(self.request("/api/v1/library/unknown-file")[0], 400)
        self.assertEqual(self.request("/api/v1/playback", {"vehicles": 999})[0], 422)
        self.assertEqual(self.request("/api/v1/decisions/99999")[0], 404)

    def test_playback_receipt_and_reproduction(self):
        receipt_ids = []
        for _ in range(2):
            code, job = self.request("/api/v1/playback", {"hours": 6})
            self.assertEqual(code, 202)
            result = self.wait_job(job["id"])
            self.assertEqual(result["status"], "completed", result["report"])
            receipt_ids.append(result["report"]["receipt"])
        self.assertEqual(*receipt_ids)
        code, receipt = self.request("/api/v1/receipts/"+receipt_ids[0])
        self.assertEqual(code, 200)
        output = receipt["output"]
        self.assertEqual(output["data_class"], "synthetic_simulation")
        self.assertEqual(len(output["initial"]), 12)
        self.assertTrue(output["legs"])
        self.assertTrue(output["transitions"])
        self.assertTrue(all(leg["miles"] >= 0 for leg in output["legs"]))

    def test_published_research(self):
        for phase in ("3", "45"):
            code, benchmark = self.request("/api/v1/benchmark?phase="+phase)
            self.assertEqual(code, 200)
            self.assertTrue(benchmark["effects"])
        self.assertEqual(self.request("/api/v1/idle")[0], 200)
        self.assertTrue(self.request("/api/v1/decisions/0")[1]["actions"])
