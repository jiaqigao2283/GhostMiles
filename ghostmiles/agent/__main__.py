"""Offline GhostMiles research service and tooling command line."""
import argparse
import json
from pathlib import Path
import sys

from ghostmiles.ingest import ROOT

from .contracts import ResearchError
from .evidence import validate, verify_bundle
from .registry import Registry
from .render import markdown
from .service import Service
from .tools import Budget, ResearchTools
from time import monotonic


def dump(data) -> str:
    return json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+"\n"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for name in ("run","submit"):
        cmd=sub.add_parser(name)
        cmd.add_argument("question")
    cmd=sub.add_parser("execute")
    cmd.add_argument("job")
    for name in ("run","execute"):
        cmd=sub.choices[name]
        cmd.add_argument("--seconds",type=float,default=60)
        cmd.add_argument("--format",choices=("json","markdown"),default="markdown")
    for name in ("inspect","trace","cancel","verify","bundle"):
        cmd=sub.add_parser(name)
        cmd.add_argument("job")
    sub.add_parser("history")
    sub.add_parser("verify-bundle",help="Validate an exported evidence bundle read as JSON on stdin")
    cmd=sub.add_parser("receipt")
    cmd.add_argument("receipt")
    cmd=sub.add_parser("reference")
    cmd.add_argument("identifier",choices=("provenance","phase4","phase45","idle_map"))
    cmd=sub.add_parser("simulation")
    cmd.add_argument("case")
    cmd.add_argument("--policies",nargs="+",required=True)
    cmd.add_argument("--seeds",nargs="+",type=int,required=True)
    cmd.add_argument("--vehicles",type=int)
    cmd.add_argument("--passenger-scale",type=float,default=1)
    cmd.add_argument("--delivery-scale",type=float,default=1)
    args=parser.parse_args()
    if args.command=="verify-bundle":
        try:
            verify_bundle(json.load(sys.stdin))
        except (ValueError,TypeError,KeyError):
            print("Evidence bundle validation failed",file=sys.stderr)
            raise SystemExit(2) from None
        print(dump({"validation":"passed"}),end="")
        return
    registry=Registry(ROOT/"data/derived/phase5/registry.sqlite")
    service=Service(registry,ResearchTools())
    command=args.command
    try:
        if command in {"run","submit"}:
            job=service.submit(args.question)
            if command=="submit":
                print(dump({"job":job}),end="")
                return
        else:
            job=getattr(args,"job",None)
        if command in {"run","execute"}:
            report=service.execute(job,seconds=args.seconds)
            print(dump({"job":job,"report":report}) if args.format=="json" else markdown(report),end="")
            print(f"Job {job}",file=sys.stderr)
            if report["status"]!="completed":
                raise SystemExit(2)
        elif command=="inspect":
            print(dump(service.inspect(job)),end="")
        elif command=="trace":
            print(dump(registry.events(job)),end="")
        elif command=="cancel":
            print(dump({"cancel_requested":service.cancel(job)}),end="")
        elif command=="history":
            print(dump(registry.recent()),end="")
        elif command=="receipt":
            receipt=registry.receipt(args.receipt)
            if receipt is None:
                raise ResearchError("Unknown evidence receipt")
            print(dump(receipt),end="")
        elif command in {"verify","bundle"}:
            report=service.inspect(job)["report"]
            if report is None:
                raise ResearchError("Job has no terminal report")
            validate(report,registry.receipt)
            if command=="verify":
                print(dump({"job":job,"status":report["status"],"validation":"passed"}),end="")
            else:
                ids={r["receipt"] for r in report["evidence"]}
                print(dump({"schema_version":1,"report":report,"receipts":[registry.receipt(r) for r in sorted(ids)]}),end="")
        elif command=="reference":
            receipt,_=service.run_tool("reference",{"identifier":args.identifier},Budget(0,1,monotonic()+5))
            print(dump(receipt),end="")
        elif command=="simulation":
            raw={"case":args.case,"policies":tuple(args.policies),"seeds":tuple(args.seeds),"vehicles":args.vehicles,
                 "passenger_scale":args.passenger_scale,"delivery_scale":args.delivery_scale}
            receipt,_=service.run_tool("simulate",raw,Budget(96,1,monotonic()+60))
            print(dump(receipt),end="")
    except ResearchError as exc:
        print(str(exc),file=sys.stderr)
        raise SystemExit(2) from None


if __name__=="__main__":
    main()
