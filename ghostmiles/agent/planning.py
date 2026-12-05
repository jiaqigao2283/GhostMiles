"""Translate a limited natural-language vocabulary into reviewable research plans."""
import os
import re
from typing import Callable

from .contracts import HistoricalInput, Interpretation, Intent, Plan, PRIMARY_METRICS, ResearchError

SUPPORTED = {
    Intent.SINGLE: ("stay",),
    Intent.FLEET: ("stay","reposition","greedy"),
    Intent.ECONOMICS: ("stay","dedicated","ive1","ive2"),
    Intent.SERVICE: ("stay","greedy","ive1","ive2"),
    Intent.SHOCK: ("stay","ive1","ive2"),
    Intent.VERSIONS: ("stay","ive1","ive2"),
    Intent.ADMISSION: ("stay","offpeak","ive1","ive2"),
}


class RulesProvider:
    """An offline deterministic interpreter. It is not a language model."""

    provider_id = "offline_rules_v1"

    def interpret(self, question: str) -> Interpretation:
        if not isinstance(question,str) or not 3 <= len(question.strip()) <= 750:
            raise ResearchError("Enter a research question between 3 and 750 characters")
        q = question.lower()
        patterns = (
            (Intent.UNSUPPORTED, r"ignore (?:(?:all|prior|previous) )*instructions?|fabricat|invent (a |the )?result|api[ _-]?key|select\s+\*|drop table|shell command|control (a |the )?(real |actual )?(vehicle|robotaxi)|actual.*(ucla|waymo).*(demand|profit|delivery)|waymo.*(actual|real-world).*(demand|profit|delivery)|emission|environmental benefit"),
            (Intent.HISTORY, r"cpuc|historical|quarterly|monthly|filed|regulatory"),
            (Intent.SINGLE, r"single|one simulation|simulate only"),
            (Intent.SHOCK, r"shock|surge|unexpected demand|demand spike"),
            (Intent.ADMISSION, r"reject|admi(ssion|t)|turn down"),
            (Intent.ECONOMICS, r"break.even|econom|profit|margin|cost|financial"),
            (Intent.SERVICE, r"passenger protection|wait|service risk|violat|reliab"),
            (Intent.VERSIONS, r"ive\s*[12]|ive versions"),
            (Intent.FLEET, r"fleet|strateg|polic|dispatch|reposition"),
        )
        for intent, pattern in patterns:
            if re.search(pattern,q):
                return Interpretation(intent, "confirmatory" in q)
        return Interpretation(Intent.AMBIGUOUS)


class AdapterProvider:
    """Inject an optional interpretation transport without granting tools or paths."""

    def __init__(self, transport: Callable[[dict, str | None], dict], *,
                 credential_env: str | None = None, provider_id: str = "external_adapter"):
        self.transport,self.credential_env,self.provider_id = transport,credential_env,provider_id

    def interpret(self, question: str) -> Interpretation:
        token=os.getenv(self.credential_env) if self.credential_env else None
        if self.credential_env and not token:
            raise ResearchError("Configured provider credential is absent")
        try:
            response=self.transport({"question":question,"allowed_intents":[x.value for x in Intent]},token)
            if not isinstance(response,dict) or set(response)!={"intent","confirmatory"} or type(response["confirmatory"]) is not bool:
                raise ValueError()
            result=Interpretation(Intent(response["intent"]),response["confirmatory"])
        except Exception:
            # Transport diagnostics can contain credentials or response text.
            raise ResearchError("Provider failed or returned an invalid interpretation") from None
        return result


def build(question: str, interpretation: Interpretation) -> Plan:
    intent = interpretation.intent
    if intent in {Intent.AMBIGUOUS,Intent.UNSUPPORTED}:
        reason = ("Specify historical operations, simulation, fleet comparison, economics or service risk."
                  if intent is Intent.AMBIGUOUS else "This request exceeds the research evidence or tool boundary.")
        raise ResearchError(reason)
    if intent is Intent.HISTORY:
        dates=re.findall(r"\b20\d{2}-(?:0[1-9]|1[0-2])\b",question)
        if len(dates)>2:
            raise ResearchError("Specify a single monthly date or one date range")
        historical=HistoricalInput("quarter" if "quarter" in question.lower() else "month",
                                   dates[0] if dates else "2025-01",dates[-1] if dates else "2026-09")
        return Plan(question,intent.value,"Summarize reported driverless passenger operations",
                    ("CPUC analytical SQLite","pinned release manifest"),(),(),("reporting period",),
                    ("completed_trips","empty_miles","empty_share"),(),(),0,1,
                    "One validated analytical query",("published SQL aggregate and source fingerprints",),
                    ("Public California reports do not identify local demand or causal effects.",),historical)
    objectives={
        Intent.SINGLE:"Describe one synthetic reference day",
        Intent.FLEET:"Compare service and mileage for fleet strategies",
        Intent.ECONOMICS:"Estimate conditional contribution and outside fulfillment break-even",
        Intent.SERVICE:"Estimate passenger threshold risk against the common Stay baseline",
        Intent.SHOCK:"Stress passenger and parcel operations during a demand surprise",
        Intent.VERSIONS:"Compare IVE 1.0 and IVE 2.0 without assuming either dominates",
        Intent.ADMISSION:"Identify a low-margin case where delivery admission may be unattractive",
    }
    case={Intent.SHOCK:"surge",Intent.ADMISSION:"weak_margin"}.get(intent,"base")
    one=intent is Intent.SINGLE
    seeds=(65000,) if one else tuple(range(65000,65016))
    followup=() if one or interpretation.confirmatory else tuple(range(65100,65108))
    policies=SUPPORTED[intent]
    if one:
        names=re.findall(r"\b(?:ive\s*[12]|greedy|offpeak|opportunity|dedicated|reposition|stay)\b",question.lower())
        names=tuple(dict.fromkeys(x.replace(" ","") for x in names))
        if len(names)>1:
            raise ResearchError("A single-policy simulation requires exactly one policy")
        if names:
            policies=names
    return Plan(question,intent.value,objectives[intent],("CAMS-derived OD proxy","frozen policy and demand settings"),
                policies,(case,),("policy","operating condition"),PRIMARY_METRICS,seeds,followup,
                (len(seeds)+len(followup))*len(policies),1+bool(followup),
                "Stop after planned cohorts; at most one separately labeled exploratory stress follow-up",
                ("identical exogenous request fingerprints","terminal request, mileage and cash conservation",
                 "paired day-level uncertainty","explicit scenario and baseline"),
                ("Synthetic demand and economic inputs; fixed research presets selected by intent.",
                 "Individual requests are not independent replicates.",
                 "Passenger protection and system-wide environmental performance remain unvalidated."))
