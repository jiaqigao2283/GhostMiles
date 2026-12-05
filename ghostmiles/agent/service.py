"""Bounded, replayable workflow with explicit scientific and failure states."""
from dataclasses import asdict
from time import monotonic

from .contracts import Canceled, DataUnavailable, Intent, Interpreter, ResearchError
from .evidence import assess, from_receipt, validate
from .planning import RulesProvider, build
from .registry import Registry
from .tools import Budget, ResearchTools, canonical, digest


class Service:
    """Typed local service boundary suitable for a future HTTP adapter."""

    def __init__(self, registry: Registry, tools: ResearchTools, provider: Interpreter | None = None):
        self.registry,self.tools,self.provider=registry,tools,provider or RulesProvider()

    def submit(self, question: str) -> str:
        return self.registry.submit(question)

    def inspect(self, job: str) -> dict:
        return self.registry.inspect(job)

    def cancel(self, job: str) -> bool:
        return self.registry.cancel(job)

    def run_tool(self,name: str,raw: dict,budget: Budget) -> tuple[dict,bool]:
        budget.check()
        tool=self.tools.tools.get(name)
        if tool is None:
            raise ResearchError("Unknown local tool")
        try:
            args=tool.schema(**raw)
        except (TypeError,AttributeError) as exc:
            raise ResearchError("Input does not satisfy the tool schema") from exc
        source=self.tools.provenance(name,raw)
        key={"schema_version":1,"tool":name,"arguments":asdict(args),"source":source}
        if cached:=self.registry.receipt(digest(key)):
            budget.step()
            return cached,True
        result=tool.run(raw,budget)
        budget.check()
        if source!=self.tools.provenance(name,raw):
            raise DataUnavailable("A pinned input changed during tool execution; retry against a stable snapshot")
        return self.registry.put(key,result),False

    def execute(self, job: str, *, seconds: float = 60) -> dict:
        if type(seconds) not in (int,float) or not 0.01<=seconds<=120:
            raise ResearchError("Execution budget must be between .01 and 120 seconds")
        if not self.registry.begin(job):
            raise ResearchError("Job is already running or terminal")
        question=self.inspect(job)["question"]
        plan=None
        artifacts=[]
        def event(state,**payload):
            self.registry.event(job,state,payload)

        def work(scope,name,args,budget):
            event("tool_started",scope=scope,tool=name,arguments=args)
            try:
                receipt,cached=self.run_tool(name,args,budget)
            except (ResearchError,OSError):
                event("tool_failed",scope=scope,tool=name)
                raise
            artifacts.append((scope,receipt))
            event("tool_finished",scope=scope,tool=name,receipt=receipt["id"],
                  source=receipt["key"]["source"],cached=cached)

        try:
            event("interpreting",provider=self.provider.provider_id)
            # The offline safety boundary runs even with an external intent parser.
            if RulesProvider().interpret(question).intent is Intent.UNSUPPORTED:
                raise ResearchError("Unsupported real-world or unrestricted tool request.")
            intent=self.provider.interpret(question)
            if intent.intent is Intent.AMBIGUOUS:
                raise ResearchError("Specify historical operations, simulation, fleet comparison, economics or service risk.")
            plan=build(question,intent)
            event("planned",plan=asdict(plan))
            budget=Budget(plan.max_runs,plan.max_steps,monotonic()+seconds,
                          lambda:self.inspect(job)["cancel_requested"],
                          lambda completed,total:event("cohort_finished",completed=completed,total=total))
            if intent.intent is Intent.HISTORY:
                work("primary","historical",asdict(plan.history),budget)
            else:
                args={"case":plan.cases[0],"policies":plan.policies,"seeds":plan.seeds}
                work("primary","simulate",args,budget)
                primary=artifacts[0][1]["output"]["analysis"]
                if plan.followup_seeds and followup_needed(primary):
                    args=args|{"case":"base" if args["case"]!="base" else "surge","seeds":plan.followup_seeds}
                    event("followup_planned",case=args["case"],
                          rationale="Primary service, mileage or contribution evidence is inconclusive or mixed.")
                    try:
                        work("exploratory_followup","simulate",args,budget)
                    except (ResearchError,OSError) as exc:
                        if self.inspect(job)["cancel_requested"]:
                            raise Canceled("Canceled during exploratory follow-up") from None
                        event("followup_unavailable",error=type(exc).__name__,
                              rationale="Retain the independently validated primary experiment.")
            event("reviewing",source_count=len(artifacts),rationale="Reconstruct all numerical claims from tool receipts.")
            report=assemble(question,plan,artifacts,"completed",self.provider.provider_id)
            validate(report,self.registry.receipt)
        except Canceled as e:
            report=assemble(question,plan,artifacts,"canceled",self.provider.provider_id,str(e))
        except DataUnavailable as e:
            report=assemble(question,plan,artifacts,"incomplete",self.provider.provider_id,str(e))
        except ResearchError as e:
            report=assemble(question,plan,artifacts,"rejected" if plan is None else "incomplete",
                            self.provider.provider_id,str(e))
        except (OSError,ValueError,RuntimeError,KeyError) as e:
            # Do not serialize unrestricted exceptions, local paths or provider tokens.
            event("internal_failure",error=type(e).__name__)
            report=assemble(question,plan,artifacts,"failed",self.provider.provider_id,
                            "A local tool failed; inspect the categorized trace and pinned inputs.")
        status=self.registry.finish(job,report["status"],report)
        event("terminal",status=status)
        return self.inspect(job)["report"]


def followup_needed(analysis: dict) -> bool:
    estimates=analysis["paired_effects"]
    for contrast in estimates.values():
        metrics=[contrast[k] for k in ("served_rate","total_miles","contribution") if k in contrast]
        if any(m["ci95_low"]<=0<=m["ci95_high"] for m in metrics):
            return True
        if (contrast.get("served_rate",{}).get("mean",0)>0
            and contrast.get("total_miles",{}).get("mean",0)>0):
            return True
    return False


def assemble(question,plan,artifacts,status,provider,message=None) -> dict:
    refs=[{"scope":scope,"receipt":r["id"],"output_sha256":r["output_sha256"],
           "source":r["key"]["source"],"case":r["output"].get("case")} for scope,r in artifacts]
    claims=[claim for scope,r in artifacts for claim in from_receipt(r,scope)] if status=="completed" else []
    decision,recommendations=assess(artifacts,plan.intent if plan else "") if status=="completed" else (
        message or "Research did not complete",["Review the task status before using the findings."]
    )
    return {"schema_version":1,"status":status,"question":question,"provider":provider,
            "plan":asdict(plan) if plan else None,"decision":decision,"recommendations":recommendations,
            "claims":claims,"evidence":refs}
