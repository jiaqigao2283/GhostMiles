"""Deterministic evidence selection, reconstruction and report validation."""
from dataclasses import dataclass, asdict

from .contracts import METRICS, PRIMARY_METRICS, ResearchError
from .tools import analyze, digest, validate_run


@dataclass(frozen=True)
class Claim:
    receipt: str
    scope: str
    metric: str
    policy: str | None
    baseline: str | None
    statistic: str
    value: float
    unit: str
    data_class: str
    interval: tuple[float,float] | None
    n: int | None


def from_receipt(receipt: dict, scope: str) -> list[dict]:
    out=receipt["output"]
    data_class=out["data_class"]
    facts=[]
    def claim(metric,value,*,policy=None,baseline=None,statistic,n=None,ci=None):
        if value is not None:
            facts.append(asdict(Claim(receipt["id"],scope,metric,policy,baseline,statistic,value,
                                      METRICS[metric][0],data_class,ci,n)))
    if receipt["key"]["tool"]=="historical" and data_class=="observed_regulatory_filing":
        for metric,value in out["summary"].items():
            claim(metric,value,statistic="filed aggregate",n=out["month_count"])
    elif receipt["key"]["tool"]=="simulate" and data_class=="synthetic_simulation":
        stats=out["analysis"]
        for p,means in stats["means"].items():
            for k in PRIMARY_METRICS+("completed_trips","unserved","wait_mean_served_s"):
                if k in means:
                    claim(k,means[k]["mean"],policy=p,statistic="daily mean",n=means[k]["n"])
        for p,effects in stats["paired_effects"].items():
            for k in PRIMARY_METRICS:
                if k in effects:
                    e=effects[k]
                    claim(k,e["mean"],policy=p,baseline=stats["baseline"],
                          statistic="paired daily mean difference",n=e["n"],ci=(e["ci95_low"],e["ci95_high"]))
        for k in PRIMARY_METRICS:
            if k in stats["ive2_minus_ive1"]:
                e=stats["ive2_minus_ive1"][k]
                claim(k,e["mean"],policy="ive2",baseline="ive1",
                      statistic="paired daily mean difference",n=e["n"],ci=(e["ci95_low"],e["ci95_high"]))
        for p,e in stats["service_risk"].items():
            claim("service_violation",e["rate"],policy=p,baseline=stats["baseline"],
                  statistic="observed threshold rate",n=e["n"],ci=(e["ci95_low"],e["ci95_high"]))
        for p,metrics in stats["outside_thresholds"].items():
            for k,v in metrics.items():
                claim(k,v,policy=p,baseline=stats["baseline"],statistic="fixed-policy displaced-order threshold")
    return facts


def assess(artifacts: list[tuple[str,dict]], intent: str) -> tuple[str,list[str]]:
    """Interpret only supported comparisons, with deliberately narrow language."""
    if not artifacts:
        return "Insufficient evidence",["The workflow did not produce validated numerical evidence."]
    out=artifacts[0][1]["output"]
    if out["data_class"]=="observed_regulatory_filing":
        return "Descriptive regulatory findings",["Use the filed aggregates as a historical reference."]
    a=out["analysis"]
    if not a["paired_effects"]:
        return "One synthetic day; comparative evidence is insufficient",[
            "Use paired independent days before comparing policies."]
    e=a["paired_effects"]
    general=["Compare absolute mileage, service and contribution jointly.",
             "Any operating recommendation is conditional on the tested assumptions."]
    signals=[]
    for p,effect in e.items():
        service=effect.get("served_rate")
        miles=effect.get("total_miles")
        margin=effect.get("contribution")
        if service and miles and service["ci95_low"]>0 and miles["ci95_low"]>0:
            signals.append(f"{p} improved completion while increasing fleet mileage.")
        if margin and margin["ci95_high"]<0:
            signals.append(f"{p} showed an unfavorable modeled contribution contrast against the baseline.")
    direct=a["ive2_minus_ive1"]
    if direct:
        c=direct["contribution"]
        if c["ci95_low"]<=0<=c["ci95_high"]:
            general.append("The directly paired IVE 2.0 versus IVE 1.0 contribution interval includes zero.")
    if any(risk["events"] for risk in a["service_risk"].values()):
        general.append("At least one evaluated policy breached the daily passenger threshold. Reliable protection is not established.")
    else:
        general.append("An absence of sampled violations does not establish reliable passenger protection.")
    if signals:
        return "Conditional trade-offs or unfavorable contrasts", signals+general
    return "No clear overall policy winner on the tested evidence",general


def validate(report: dict, lookup) -> None:
    """Reconstruct every numerical claim from sealed receipts, including provenance."""
    refs=report["evidence"]
    if len({(r["receipt"],r["scope"]) for r in refs})!=len(refs):
        raise ResearchError("Duplicate report evidence scope")
    artifacts=[]
    generated=[]
    for ref in refs:
        receipt=lookup(ref["receipt"])
        if receipt is None or ref["output_sha256"]!=receipt["output_sha256"] or ref["source"]!=receipt["key"]["source"]:
            raise ResearchError("Evidence receipt or provenance changed")
        if (digest(receipt["key"])!=ref["receipt"] or digest(receipt["output"])!=receipt["output_sha256"]):
            raise ResearchError("Evidence content fingerprint failed")
        if ref["scope"] not in {"primary","exploratory_followup"} or ref["case"]!=receipt["output"].get("case"):
            raise ResearchError("Evidence scope or scenario does not match its receipt")
        if report["status"]=="completed":
            plan=report["plan"]
            arguments=receipt["key"]["arguments"]
            out=receipt["output"]
            if plan["intent"]=="history":
                if receipt["key"]["tool"]!="historical" or arguments!=plan["history"] or ref["scope"]!="primary":
                    raise ResearchError("Historical receipt does not match the query plan")
                aggregate=out["summary"]
                fields=("completed_trips","empty_miles","total_miles")
                if any(abs(sum(row[k] for row in out["series"])-aggregate[k])>1e-5 for k in fields):
                    raise ResearchError("Filed period aggregates do not reconcile")
                if aggregate["total_miles"] and abs(
                    aggregate["empty_miles"]/aggregate["total_miles"]-aggregate["empty_share"]
                )>1e-10:
                    raise ResearchError("Filed empty-share identity does not reconcile")
            else:
                followup=ref["scope"]=="exploratory_followup"
                expected_case=("base" if plan["cases"][0]!="base" else "surge") if followup else plan["cases"][0]
                expected_seeds=plan["followup_seeds"] if followup else plan["seeds"]
                if (receipt["key"]["tool"]!="simulate" or arguments["case"]!=expected_case
                        or list(arguments["seeds"])!=list(expected_seeds)
                        or list(arguments["policies"])!=list(plan["policies"])):
                    raise ResearchError("Simulation receipt does not match the experiment plan")
                for row in out["rows"]:
                    validate_run(row)
                if digest(analyze(out["rows"],tuple(plan["policies"])))!=digest(out["analysis"]):
                    raise ResearchError("Stored statistics do not reproduce from simulated cohort rows")
        artifacts.append((ref["scope"],receipt))
        generated.extend(from_receipt(receipt,ref["scope"]))
    if report["status"]=="completed":
        if not refs or refs[0]["scope"]!="primary" or digest(generated)!=digest(report["claims"]):
            raise ResearchError("A quantitative claim does not match its evidence, units or baseline")
        decision,notes=assess(artifacts,report["plan"]["intent"])
        if decision!=report["decision"] or notes!=report["recommendations"]:
            raise ResearchError("Interpretation is not supported by the locked review rules")
    elif report["claims"]:
        raise ResearchError("Partial or failed reports cannot carry final claims")

def verify_bundle(bundle: dict) -> None:
    """Check a portable artifact without opening the research registry."""
    if bundle.get("schema_version")!=1:
        raise ResearchError("Unsupported evidence bundle version")
    receipts={r["id"]:r for r in bundle["receipts"]}
    if len(receipts)!=len(bundle["receipts"]) or set(receipts)!={r["receipt"] for r in bundle["report"]["evidence"]}:
        raise ResearchError("Bundle receipt membership failed")
    validate(bundle["report"],receipts.get)
