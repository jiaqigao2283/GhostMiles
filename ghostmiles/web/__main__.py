"""Serve the GhostMiles research terminal on loopback only."""
import argparse
import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
import json
import logging
import re
from urllib.parse import parse_qs, urlsplit

from ghostmiles.agent.contracts import DataUnavailable, HistoricalInput, ResearchError
from ghostmiles.agent.render import markdown
from ghostmiles.ingest import ROOT

from . import data
from .playback import PLAY_POLICIES
from .service import Platform, QueueFull

CACHE_CONTROL="no-store"
STATIC={"/":("index.html","text/html"),"/styles.css":("styles.css","text/css"),
        "/app.js":("app.js","text/javascript"),"/charts.js":("charts.js","text/javascript"),
        "/workspace.js":("workspace.js","text/javascript"), "/research.js":("research.js","text/javascript"),
        "/geo-map.js":("geo-map.js","text/javascript"),
        "/vendor/leaflet.js":("vendor/leaflet.js","text/javascript"),
        "/vendor/leaflet.css":("vendor/leaflet.css","text/css"),
        "/geography/west-la-fallback.js":("geography/west-la-fallback.js","text/javascript")}


STATIC.update({
    "/editorial/overview.js": ("editorial/overview.js", "text/javascript"),
    "/editorial/atlas-base.js": ("editorial/atlas-base.js", "text/javascript"),
    "/editorial/atlas-relief.webp": ("editorial/atlas-relief.webp", "image/webp"),
    "/editorial/scope.json": ("editorial/scope.json", "application/json"),
    "/editorial/style.css": ("editorial/style.css", "text/css"),
    "/editorial/media/newsreader.woff2": ("editorial/media/newsreader.woff2", "font/woff2"),
    **{f"/editorial/media/{name}{suffix}.webp": (f"editorial/media/{name}{suffix}.webp", "image/webp")
       for name in ("westwood", "side", "front", "study") for suffix in ("", "-small")},
})


class HTTPProblem(Exception):
    def __init__(self,status,message):
        self.status,self.message=status,message


class Handler(BaseHTTPRequestHandler):
    server_version = "GhostMiles"
    sys_version = ""
    timeout = 5

    def log_request(self, code="-", size="-"):
        # Exclude raw paths, queries and request bodies from application logs.
        logging.info("Local HTTP %s %s", getattr(self, "command", None) or "invalid", code)

    def log_error(self, format, *args):
        logging.warning("Local HTTP protocol or connection error")

    @property
    def platform(self):
        return self.server.platform

    def allowed(self):
        return {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"}

    def serve(self,method):
        try:
            hosts = self.headers.get_all("Host", [])
            if len(hosts) != 1 or hosts[0] not in self.allowed():
                raise HTTPProblem(403,"Request must address the local research service")
            if method=="POST":
                origins = self.headers.get_all("Origin", [])
                expected = f"http://{self.headers['Host']}"
                if origins and origins != [expected]:
                    raise HTTPProblem(403,"Cross-origin mutation is prohibited")
            if len(self.path) > 2048:
                raise HTTPProblem(414, "Request target is too long")
            request = urlsplit(self.path)
            if request.scheme or request.netloc or request.fragment:
                raise HTTPProblem(400, "Use a local origin-relative request target")
            self.route(method, request.path, parse_qs(request.query, keep_blank_values=True, max_num_fields=12))
        except HTTPProblem as exc:
            self.send_json(exc.status,{"error":{"status":exc.status,"message":exc.message}})
        except QueueFull as exc:
            self.send_json(429,{"error":{"status":429,"message":str(exc)}})
        except (DataUnavailable,FileNotFoundError):
            self.send_json(503,{"error":{"status":503,"message":"Required pinned research data are unavailable."}})
        except (ResearchError,ValueError,TypeError):
            # Do not serialize exception details containing attacker-controlled keys or paths.
            self.send_json(422,{"error":{"status":422,"message":"Invalid input or unsupported research request. Check field bounds and identifiers."}})
        except (BrokenPipeError,ConnectionResetError):
            return
        except TimeoutError:
            self.send_json(408,{"error":{"status":408,"message":"Request timed out."}})
        except Exception:
            logging.exception("Local request failed")
            self.send_json(500,{"error":{"status":500,"message":"The local research service encountered an error."}})

    def do_GET(self):
        self.serve("GET")

    def do_POST(self):
        self.serve("POST")

    def route(self,method,path,query):
        platform=self.platform
        if method=="GET" and path in STATIC:
            file,mime=STATIC[path]
            return self.send_bytes(200,(ROOT/"web"/file).read_bytes(),mime)
        if method == "GET" and path == "/api/v1/geography/zones":
            return self.send_json(200, {"zones": data.zones()})
        if method == "GET" and path == "/editorial/atlas-streets.json":
            streets = ROOT / "web/editorial/atlas-streets.json.gz"
            return self.send_bytes(200, streets.read_bytes(), "application/json", encoding="gzip")
        if method == "GET" and path == "/api/v1/geography/west-la":
            streets = ROOT / "web/geography/west-la-streets.json.gz"
            return self.send_bytes(200, streets.read_bytes(), "application/json", encoding="gzip")
        if method=="GET" and path=="/api/v1/health":
            return self.send_json(200,{"status":"ready","provider":"offline_rules_v1","local_only":True})
        if method=="GET" and path=="/api/v1/readiness":
            inputs = {
                "analytical_db": platform.tools.db,
                "road_cache": platform.tools.roads,
                "simulation_config": platform.tools.scenario,
                "ive_v1_config": platform.tools.phase4,
                "ive_v2_config": platform.tools.settings,
            }
            missing = [name for name, file in inputs.items() if not file.is_file()]
            return self.send_json(503 if missing else 200, {"ready": not missing, "missing": missing})
        if method=="GET" and path=="/api/v1/overview":
            hist=data.history(platform.tools,HistoricalInput())
            bench=data.benchmark("45")
            return self.send_json(200,{
                "history":hist,"filed_trip_records":data.filed_trip_records(platform.tools),"policies":{p:data.POLICY_LABELS[p] for p in PLAY_POLICIES},
                "ive_effects":[r for r in bench["effects"] if r["case"]=="base" and r["policy"]=="ive2"
                               and r["reference"]=="ive1" and r["metric"] in {"total_miles","served_rate","contribution","completely_empty_miles"}],
                "jobs":platform.registry.recent(6),"provider":"offline_rules_v1",
                "sources":{"historical":"reports/PHASE1_FINDINGS.md","benchmark":"reports/PHASE45_FINDINGS.md"}})
        if method=="GET" and path in {"/api/v1/history","/api/v1/history.csv"}:
            if any(k not in {"grain","start","end"} or len(v)!=1 for k,v in query.items()):
                raise HTTPProblem(422,"Invalid historical filter")
            req=HistoricalInput(**{k:v[0] for k,v in query.items()})
            out=data.history(platform.tools,req)
            if path.endswith(".csv"):
                buf=StringIO()
                # Keep the Phase 7 CSV schema stable for existing consumers.
                fields = ("period", "completed_trips", "total_miles", "occupied_miles",
                          "empty_miles", "empty_share", "empty_per_trip")
                writer=csv.DictWriter(buf,fields,extrasaction="ignore")
                writer.writeheader()
                writer.writerows(out["series"])
                return self.send_bytes(200,buf.getvalue().encode(),"text/csv","ghostmiles-history.csv")
            return self.send_json(200,out)
        if method=="GET" and path=="/api/v1/provenance":
            return self.send_json(200,json.loads((ROOT/"data/real/sources.json").read_text()))
        if method=="GET" and path=="/api/v1/benchmark":
            return self.send_json(200,data.benchmark(query.get("phase",["45"])[0]))
        if method=="GET" and path=="/api/v1/idle":
            return self.send_json(200,data.idle())
        if method=="GET" and path=="/api/v1/decisions":
            return self.send_json(200,[{k:v for k,v in row.items() if k!="actions"}|{"index":i}
                                      for i,row in enumerate(data.trace())])
        if method=="GET" and path.startswith("/api/v1/decisions/"):
            token=path.rsplit("/",1)[-1]
            if not token.isdigit() or len(token)>4 or int(token)>=len(data.trace()):
                raise HTTPProblem(404,"Decision not found")
            return self.send_json(200,data.trace()[int(token)])
        if method=="GET" and path=="/api/v1/library":
            return self.send_json(200,data.catalog())
        if method=="GET" and path.startswith("/api/v1/library/"):
            return self.send_json(200,data.document(path.rsplit("/",1)[-1]))
        if method=="GET" and path=="/api/v1/jobs/history":
            if any(key not in {"q","status","offset","order"} or len(values)!=1 for key,values in query.items()):
                raise HTTPProblem(422, "Invalid registry filter")
            values = {key: parts[0] for key,parts in query.items()}
            return self.send_json(200, platform.registry.browse(query=values.get("q",""),
                status=values.get("status",""), offset=int(values.get("offset","0")), order=values.get("order","newest")))
        if method=="GET" and path=="/api/v1/jobs":
            return self.send_json(200,platform.registry.recent())
        if method=="POST" and path=="/api/v1/plan":
            obj=self.read_json()
            if set(obj)!={"question"}:
                raise HTTPProblem(422,"Supply one research question")
            try:
                return self.send_json(200,platform.plan(obj["question"]))
            except ResearchError as exc:
                raise HTTPProblem(422,str(exc)) from None
        if method=="POST" and path in {"/api/v1/agent","/api/v1/playback","/api/v1/experiment"}:
            return self.send_json(202,platform.enqueue(path.rsplit("/",1)[-1],self.read_json()))
        if path.startswith("/api/v1/jobs/"):
            ids=path.removeprefix("/api/v1/jobs/").split("/")
            jid=ids[0]
            sub=ids[1:]
            if method=="POST" and sub==["cancel"]:
                if self.read_json():
                    raise HTTPProblem(422, "Cancellation accepts an empty object")
                platform.registry.inspect(jid)
                return self.send_json(200,{"cancel_requested":platform.registry.cancel(jid)})
            if method=="GET":
                entry=platform.registry.inspect(jid)
                if not sub:
                    return self.send_json(200,entry)
                if sub==["events"]:
                    return self.send_json(200,platform.registry.events(jid))
                report=entry["report"]
                if not report:
                    raise HTTPProblem(409,"Report is not yet available")
                if sub==["report.json"]:
                    return self.send_bytes(200,json.dumps(report,indent=2).encode(),"application/json","ghostmiles-report.json")
                if sub==["report.md"]:
                    if "claims" not in report:
                        return self.send_bytes(200,custom_markdown(report,platform).encode(),
                                               "text/markdown","ghostmiles-experiment.md")
                    return self.send_bytes(200,markdown(report).encode(),"text/markdown","ghostmiles-report.md")
        if method=="GET" and path.startswith("/api/v1/receipts/"):
            item=platform.registry.receipt(path.rsplit("/",1)[-1])
            if not item:
                raise HTTPProblem(404,"Evidence receipt not found")
            return self.send_json(200,item)
        raise HTTPProblem(404,"This local endpoint does not exist")

    def read_json(self):
        if self.headers.get_content_type()!="application/json":
            raise HTTPProblem(415,"Use application/json")
        lengths = self.headers.get_all("Content-Length", [])
        if self.headers.get_all("Transfer-Encoding") or len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,10}", lengths[0]):
            raise HTTPProblem(400, "Supply exactly one valid Content-Length")
        length = int(lengths[0])
        if not 0<length<=16_384:
            raise HTTPProblem(413,"Request exceeds the local content limit")
        raw = self.rfile.read(length)
        if len(raw) != length:
            raise HTTPProblem(400, "Incomplete JSON body")
        out = json.loads(raw.decode("utf-8"), parse_constant=reject_nonfinite, object_pairs_hook=unique_object)
        json.dumps(out, ensure_ascii=False, allow_nan=False).encode("utf-8")
        if not isinstance(out,dict):
            raise HTTPProblem(422,"Expected a JSON object")
        return out

    def send_json(self,status,data):
        self.send_bytes(status,json.dumps(data,ensure_ascii=False,allow_nan=False).encode(),"application/json")

    def send_bytes(self,status,payload,mime,download=None,*,encoding=None):
        self.send_response(status)
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Content-Length",str(len(payload)))
        if encoding:
            self.send_header("Content-Encoding",encoding)
        self.send_header("Cache-Control",CACHE_CONTROL)
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.send_header("Referrer-Policy","no-referrer")
        if download:
            self.send_header("Content-Disposition",f'attachment; filename="{download}"')
        self.end_headers()
        self.wfile.write(payload)


def reject_nonfinite(value):
    raise ValueError("Non-finite JSON constant")


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON object member")
    return obj


def custom_markdown(report,platform):
    lines=["# GhostMiles experiment","",f"Status: {report['status']}","",
           "Synthetic scenario. See the local evidence receipt for scientific provenance.",""]
    if rid:=report.get("receipt"):
        item=platform.registry.receipt(rid)
        lines.extend([f"Evidence receipt: `{rid}`",f"Output digest: `{item['output_sha256']}`","","## Configuration","",
                      "```json",json.dumps(report["input"],indent=2),"```",""])
        out=item["output"]
        if "analysis" in out:
            lines+=["## Policy means","", "| Policy | Completion | Total miles | Contribution (modeled USD) |",
                    "| --- | ---: | ---: | ---: |"]
            for name,fields in out["analysis"]["means"].items():
                f=lambda k:fields.get(k,{}).get("mean")
                lines.append(f"| {name} | {f('served_rate')} | {f('total_miles')} | {f('contribution')} |")
        else:
            lines+=["## Playback totals",""]+[f"- {k}: {out['metrics'][k]}" for k in
                    ("completed_trips","total_miles","parcels_delivered","traction_kwh")]
    return "\n".join(lines)+"\n"


def make_server(port=8766,platform=None):
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    try:
        server.platform = platform or Platform()
    except Exception:
        server.server_close()
        raise
    return server


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8766)
    args=parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    if not 1 <= args.port <= 65535:
        parser.error("port must be between 1 and 65535")
    try:
        server = make_server(args.port)
    except (OSError, RuntimeError) as exc:
        parser.exit(1, f"GhostMiles could not start: {exc}\n")
    print(f"GhostMiles research terminal · http://127.0.0.1:{server.server_port}",flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        server.platform.close()


if __name__=="__main__":
    main()
