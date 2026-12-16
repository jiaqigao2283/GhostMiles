"""Serve the local GhostMiles data analysis project."""
import argparse
import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
import json
import sqlite3
from urllib.parse import parse_qs, urlsplit
from ghostmiles.ingest import ROOT
from . import data
from ghostmiles.dashboard import dashboard
CACHE_CONTROL="no-store"
STATIC = {
    "/": ("index.html", "text/html"),
    **{f"/{name}": (name, "text/javascript") for name in ("analysis.js", "analysis-charts.js", "app.js", "charts.js", "workspace.js", "research.js", "editorial/overview.js", "geo-map.js", "geography/west-la-fallback.js", "editorial/atlas-base.js")},
    **{f"/{name}": (name, "text/css") for name in ("styles.css", "editorial/style.css", "analysis.css")},
    "/editorial/media/hero-quarter-01.jpg": ("editorial/media/hero-quarter-01.jpg", "image/jpeg"),
    "/editorial/media/newsreader.woff2": ("editorial/media/newsreader.woff2", "font/woff2"),
    **{f"/editorial/media/{name}.webp": (f"editorial/media/{name}.webp", "image/webp") for name in ("front", "front-small", "study", "study-small")},
    **{f"/editorial/media/{name}.webp": (f"editorial/media/{name}.webp", "image/webp") for name in ("hero-quarter-01-760", "hero-quarter-01-1600", "waymo-interior-760", "waymo-interior-1440")},
    "/editorial/scope.json": ("editorial/scope.json", "application/json"),
    "/editorial/atlas-relief.webp": ("editorial/atlas-relief.webp", "image/webp"),
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.headers.get("Host") not in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}:
                return self.send_json(403, {"error": {"message": "Use the local project address"}})
            request = urlsplit(self.path)
            path = request.path
            query = parse_qs(request.query, keep_blank_values=True, max_num_fields=12)
            if path == "/editorial/atlas-streets.json":
                return self.send_bytes(200, (ROOT/"web/editorial/atlas-streets.json.gz").read_bytes(), "application/json", encoding="gzip")
            if path == "/favicon.ico":
                return self.send_bytes(204, b"", "image/x-icon")
            if path in STATIC:
                file, mime = STATIC[path]
                return self.send_bytes(200, (ROOT/"web"/file).read_bytes(), mime)
            if path == "/editorial/media/waymo-interior.jpg":
                return self.send_bytes(200, (ROOT/"data/derived/photo-preview/interior.jpg").read_bytes(), "image/jpeg")
            if path == "/api/v1/overview":
                return self.send_json(200, {"history": data.history(data.HistoricalInput()), "filed_trip_records": data.filed_trip_records()})
            if path in {"/api/v1/analysis", "/api/v1/analysis.csv"}:
                if any(k not in {"grain", "start", "end"} or len(v)!=1 for k,v in query.items()):
                    raise ValueError("Invalid analysis filter")
                out = dashboard(**{k:v[0] for k,v in query.items()})
                if path.endswith(".csv"):
                    buf = StringIO()
                    fields = [key for key in out["series"][0] if key != "counties"]
                    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
                    writer.writeheader()
                    writer.writerows(out["series"])
                    return self.send_bytes(200, buf.getvalue().encode(), "text/csv", "ghostmiles-analysis.csv")
                return self.send_json(200, out)
            if path in {"/api/v1/history", "/api/v1/history.csv"}:
                if any(k not in {"grain", "start", "end"} or len(v)!=1 for k,v in query.items()):
                    raise ValueError("Invalid historical filter")
                out = data.history(data.HistoricalInput(**{k:v[0] for k,v in query.items()}))
                if path.endswith(".csv"):
                    buf = StringIO()
                    writer = csv.DictWriter(buf, fieldnames=("period", "completed_trips", "total_miles", "occupied_miles", "empty_miles", "empty_share", "empty_per_trip"), extrasaction="ignore")
                    writer.writeheader()
                    writer.writerows(out["series"])
                    return self.send_bytes(200, buf.getvalue().encode(), "text/csv", "ghostmiles-history.csv")
                return self.send_json(200, out)
            if path == "/api/v1/provenance":
                return self.send_json(200, json.loads((ROOT/"data/real/sources.json").read_text()))
            return self.send_json(404, {"error": {"message": "Page not found"}})
        except (ValueError, TypeError) as exc:
            self.send_json(422, {"error": {"message": str(exc)}})
        except (FileNotFoundError, sqlite3.Error):
            self.send_json(503, {"error": {"message": "Required local data are unavailable"}})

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


def make_server(port=8766):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    with make_server(args.port) as server:
        print(f"GhostMiles · http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
