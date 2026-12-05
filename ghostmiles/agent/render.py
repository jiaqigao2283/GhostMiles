"""Generate human-readable reports only from structured, validated facts."""
import html
import re

from .contracts import METRICS


def plain(value: str) -> str:
    """Render user questions as inert text, including in rendered Markdown."""
    return re.sub(r"([\\`*_{}\[\]()#+.!|])",r"\\\1",html.escape(" ".join(value.split())))


def markdown(report: dict) -> str:
    plan=report["plan"]
    sections=["# GhostMiles research report","",f"**Status** {report['status']}  ",
              f"**Provider** {plain(report['provider'])}","","## Executive summary","",
              plain(report["decision"]),"","## Research question","",plain(report["question"])]
    if plan:
        sections+=["","## Research plan","",plain(plan["objective"]),"",
                   "- Data requirements: "+", ".join(plan["required_data"]),
                   "- Policies: "+(", ".join(plan["policies"]) or "Descriptive data query"),
                   "- Primary case: "+(", ".join(plan["cases"]) or "Reported months"),
                   "- Independent variables: "+", ".join(plan["independent_variables"]),
                   "- Stopping rule: "+plan["stopping_rule"],"", "## Methodology and assumptions",""]
        sections += ["- "+x for x in plan["assumptions"]+plan["validation"]]
        if plan["seeds"]:
            sections+=["",f"Primary replications planned: {len(plan['seeds'])} independent synthetic days.",
                       "Exploratory follow-up is reported separately and never pooled."]
    if report["claims"]:
        sections+=["","## Quantitative results and statistical uncertainty","",
                   "| Scope | Policy and baseline | Metric | Statistic | Estimate | Interval | n | Evidence |",
                   "| --- | --- | --- | --- | ---: | --- | ---: | --- |"]
        receipt_labels={r["receipt"]:f"E{i+1}" for i,r in enumerate(report["evidence"])}
        for c in report["claims"]:
            policy=c["policy"] or "—"
            if c["baseline"]:
                policy+=" vs "+c["baseline"]
            value=format(c["value"],",d" if type(c["value"]) is int else ",.8g")+" "+c["unit"]
            ci="—" if c["interval"] is None else " to ".join(format(v,",.6g") for v in c["interval"])
            sections.append(f"| {c['scope']} | {policy} | {METRICS[c['metric']][1]} | {c['statistic']} | "
                            f"{value} | {ci} | {c['n'] if c['n'] else '—'} | {receipt_labels[c['receipt']]} |")
        sections+=["","Intervals are nominal. Paired effects use a percentile bootstrap over independent days. "
                   "Violation probabilities use Wilson intervals. Break-even values hold policy decisions fixed."]
    sections+=["","## Operational trade-offs, economics and conditional recommendations",""]
    sections+=["- "+plain(x) for x in report["recommendations"]]
    sections+=["","## Data sources and evidence references",""]
    for i,r in enumerate(report["evidence"],start=1):
        sections.append(f"- **E{i}** `{r['receipt']}` ({r['source']['tool']}, {r['scope']}). "
                        f"Case: {r['case'] or 'filed periods'}.")
        for path,sha in sorted(r["source"]["inputs"].items()):
            sections.append(f"  - `{path}` SHA-256 `{sha}`")
    sections+=["","## Limitations and reproduction","",
               "Synthetic results are conditional on demand, road and economic proxies. They are not actual Waymo dispatch or emissions results. "
               "Historical CPUC observations are descriptive. See the JSON report for complete evidence fingerprints.",
               "Run the same research question with the pinned repository, local data and interpreter. "
               "The agent reuses compatible evidence from the registry, or runs the bounded experiment again."]
    return "\n".join(sections)+"\n"
