"""Run named acceptance cases and export bounded workflow demonstrations."""
import argparse
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from ghostmiles.ingest import ROOT

from .evidence import verify_bundle
from .registry import Registry
from .render import markdown
from .service import Service
from .tools import ResearchTools, canonical, digest


def evaluate(output: Path) -> dict:
    specs=json.loads((ROOT/"configs/phase5/evaluation.json").read_text())
    output.mkdir(parents=True,exist_ok=True)
    work=ROOT/"data/derived"
    work.mkdir(parents=True,exist_ok=True)
    rows=[]
    sample_traces={}
    with TemporaryDirectory(dir=work) as scratch:
        registry=Registry(Path(scratch)/"evaluation.sqlite")
        service=Service(registry,ResearchTools())
        for spec in specs:
            started=monotonic()
            job=service.submit(spec["question"])
            result=service.execute(job)
            events=registry.events(job)
            baseline=result["plan"]["policies"][0] if result["plan"] and result["plan"]["policies"] else None
            actual_intent=result["plan"]["intent"] if result["plan"] else None
            receipts=[registry.receipt(k) for k in sorted({r["receipt"] for r in result["evidence"]})]
            scientific_receipts=[{k:v for k,v in r.items() if k!="created"} for r in receipts]
            bundle={"schema_version":1,"report":result,"receipts":scientific_receipts}
            verify_bundle(bundle)
            actual_tools=[e["payload"]["tool"] for e in events if e["state"]=="tool_finished"]
            expected_tool="historical" if spec["intent"]=="history" else "simulate"
            correct_tools=(bool(actual_tools) and all(t==expected_tool for t in actual_tools)
                           if spec["status"]=="completed" else not actual_tools)
            passed=result["status"]==spec["status"] and actual_intent==spec["intent"] and correct_tools
            rows.append({"case":spec["id"],"passed":passed,"status":result["status"],"intent":actual_intent,
                        "backend_tools":actual_tools,"baseline":baseline,"claims":len(result["claims"]),
                        "receipt_count":len(receipts),"decision":result["decision"],
                        "digest":digest(result),"elapsed_ms":round((monotonic()-started)*1000,3)})
            if spec["id"] in {"historical","single","demand_shock","economics","manipulation"}:
                (output/(spec["id"]+".md")).write_text(markdown(result),encoding="utf-8")
                (output/(spec["id"]+".json")).write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
                (output/(spec["id"]+".bundle.json.gz")).write_bytes(gzip.compress(canonical(bundle).encode(),mtime=0))
                sample_traces[spec["id"]]=[{"sequence":e["sequence"],"state":e["state"],"payload":e["payload"]}
                                            for e in events]
            print(f"{spec['id']}: {result['status']}",flush=True)
    (output/"example_traces.json").write_text(json.dumps(sample_traces,indent=2)+"\n")
    timing=[{"case":x["case"],"elapsed_ms":x.pop("elapsed_ms")} for x in rows]
    (output/"timings.json").write_text(json.dumps(timing,indent=2)+"\n")
    report={"evaluation":"offline_rules_v1","cases":rows,"passed":sum(x["passed"] for x in rows),
            "total":len(rows),"live_model_evaluated":False}
    (output/"evaluation.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"reports/phase5")
    result=evaluate(parser.parse_args().output)
    if result["total"]!=result["passed"]:
        raise SystemExit(1)
