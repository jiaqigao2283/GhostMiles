"""Prespecified paired evaluation with frozen inputs, economic boundaries and decision evidence."""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, replace
import gzip
import json
from math import sqrt
from pathlib import Path
from statistics import mean
from time import perf_counter_ns

from ghostmiles.ingest import ROOT
from ghostmiles.ive.engine import DualFleet
from ghostmiles.ive.experiment import make_models, paired_account, parcel_stream, variants
from ghostmiles.ive.model import Economic
from ghostmiles.ive.survival import spells
from ghostmiles.phase3.demand import synthetic_day
from ghostmiles.phase3.evaluate import digest, interval, write_csv
from ghostmiles.phase3.flow import Optimized
from ghostmiles.phase3.routing import RoadNetwork
from ghostmiles.simulation.config import load_scenario
from ghostmiles.simulation.engine import Simulation
from ghostmiles.simulation.metrics import summarize
from ghostmiles.simulation.model import Outcome

from .engine import Engine
from .landmarks import LandmarkModel, calibration, landmarks
from .policy import PolicyConfig, ablation

BASE_POLICIES=("stay","reposition","dedicated","offpeak","greedy","opportunity","ive1","ive2")
ABLATIONS=("no_idle","no_multi","no_protect","no_uncertainty","no_position","no_charge")
METRICS=("contribution","total_miles","completely_empty_miles","traction_kwh","served_rate",
         "resolution_mean_s","wait_p95_served_s","parcels_delivered")


def spans(bounds):
    return range(bounds[0],bounds[1]+1)


def fit(base, phase4, design):
    forecasts,v1,_=make_models(base,phase4)
    def history(seed, *, event=False, scale=1):
        sample=synthetic_day(base,seed,weekend=False,event=event,scale=scale)
        info=Simulation(base).run(list(sample.requests))
        return landmarks(spells(info),info.scenario.horizon_seconds)
    data=[x for seed in spans(design["training_seeds"]) for x in history(seed)]
    return forecasts,v1,LandmarkModel.fit(data),history,len(data)


def wilson(k,n,z=1.95996398454):
    p=k/n
    center=(p+z*z/(2*n))/(1+z*z/n)
    half=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return max(0,center-half),min(1,center+half)


def group(rows):
    output=defaultdict(dict)
    for r in rows:
        members=output[r["case"],r["policy"]]
        if r["seed"] in members:
            raise ValueError("Duplicate experiment cell")
        members[r["seed"]]=r
    return output


def analyze(rows,design):
    groups=group(rows)
    effects,violations,pareto,outside=[],[],[],[]
    for (case,policy), members in groups.items():
        reference=groups[case,"stay"]
        if set(reference)!=set(members) or any(
            (row["px_sha"],row["parcel_sha"])!=(reference[s]["px_sha"],reference[s]["parcel_sha"])
            for s,row in members.items()
        ):
            raise ValueError("Pairing fingerprints or seeds differ")
        pairs=[(row,reference[s]) for s,row in members.items()]
        for tolerance in design["completion_loss_pp"]:
            count=sum((b["served_rate"]-a["served_rate"])*100>tolerance or
                      a["resolution_mean_s"]-b["resolution_mean_s"]>design["resolution_increase_s"]
                      for a,b in pairs)
            lo,hi=wilson(count,len(pairs))
            violations.append({"case":case,"policy":policy,"completion_tolerance_pp":tolerance,"n":len(pairs),
                               "violations":count,"rate":count/len(pairs),"ci95_low":lo,"ci95_high":hi})
        for comparator in (("stay","ive1","greedy") if policy=="ive2" else ("stay",)):
            if comparator==policy:
                continue
            other=groups[case,comparator]
            for metric in METRICS:
                values=[row[metric]-other[s][metric] for s,row in members.items()
                        if row[metric] is not None and other[s][metric] is not None]
                if len(values)>1:
                    effects.append({"case":case,"policy":policy,"reference":comparator,"metric":metric,
                                    **interval(values,94825)})
        point={k:mean(a[k] for a,_ in pairs) for k in ("contribution","total_miles",
                                                     "served_rate","parcels_delivered","traction_kwh")}
        point.update(case=case,policy=policy)
        pareto.append(point)
        if policy!="ive2":
            continue
        deliveries=sum(a["parcels_delivered"] for a,_ in pairs)
        gross=sum(a["parcel_revenue"] for a,_ in pairs)
        gain=sum(a["contribution"]-b["contribution"] for a,b in pairs)
        total_miles=sum(a["total_miles"]-b["total_miles"] for a,b in pairs)
        for miles in design["outside_miles"]:
            for fee in design["outside_fees"]:
                net_miles=[a["total_miles"]-b["total_miles"]-miles*a["parcels_delivered"] for a,b in pairs]
                net_contribution=[a["contribution"]-b["contribution"]-a["parcel_revenue"]+
                                  fee*a["parcels_delivered"] for a,b in pairs]
                mileage_ci=interval(net_miles,98103)
                margin_ci=interval(net_contribution,98104)
                outside.append({"case":case,"assumed_miles_per_outside_order":miles,"assumed_fee":fee,
                                "mean_system_delta_miles":mileage_ci["mean"],
                                "miles_ci95_low":mileage_ci["ci95_low"],"miles_ci95_high":mileage_ci["ci95_high"],
                                "mean_delta_contribution":margin_ci["mean"],"contribution_ci95_low":margin_ci["ci95_low"],
                                "contribution_ci95_high":margin_ci["ci95_high"],
                                "break_even_miles_per_displaced_order":total_miles/deliveries if deliveries else None,
                                "break_even_external_fee":(gross-gain)/deliveries if deliveries else None})
    maximize=("contribution","served_rate","parcels_delivered")
    minimize=("total_miles","traction_kwh")
    for a in pareto:
        a["frontier"]=not any(b["case"]==a["case"] and
                              all(b[k]>=a[k] for k in maximize) and all(b[k]<=a[k] for k in minimize)
                              and any(b[k]!=a[k] for k in maximize+minimize) for b in pareto)
    return effects,violations,pareto,outside


def run(base, spec, phase4, development=False):
    forecasts,v1,model,history,nfit=fit(base,phase4,spec)
    rows,timings,zones,trace,map_rows=[],[],[],[],[]
    policy_samples=[]
    bounds=spec["development_seeds" if development else "evaluation_seeds"]
    seeds=list(spans(bounds))
    for options in spec["cases"][:2] if development else spec["cases"]:
        case=options["id"]
        scenario=variants(base,options)
        forecast=forecasts[options.get("forecast","adaptive")]
        econ=Economic(**phase4["economics"])
        config=PolicyConfig(spec["lookahead_seconds"],spec["minimum_idle"],spec["max_incremental_risk"],
                            future_delivery_value=spec["opportunity_fee"],minimum_nonparcel_gain=spec["minimum_nonparcel_gain"])
        for seed in seeds:
            sample=synthetic_day(scenario,seed,weekend=False,event=options.get("surprise",False),
                                 scale=options.get("passenger_scale",1))
            parcels=parcel_stream(scenario,seed,options,phase4)
            px_sha=digest([asdict(r) for r in sample.requests])
            parcel_sha=digest([(asdict(o),asdict(d)) for o,d in parcels])
            policies=BASE_POLICIES+ABLATIONS if case=="base" else ("stay","greedy","ive1","ive2")
            for policy in policies:
                started=perf_counter_ns()
                kwargs=dict(weekend=False,forecast=forecast,availability=v1,economics=econ)
                if policy=="ive2" or policy in ABLATIONS:
                    eng=Engine(replace(scenario,seed=seed),"v2",**kwargs,
                               config=ablation(config,policy),landmark=model,
                               settings=spec|{"parcel_rate":phase4["parcel_hourly"]},
                               trace=case=="base" and policy=="ive2" and seed in seeds[:8])
                else:
                    mode={"stay":"baseline","reposition":"baseline","ive1":"ive"}.get(policy,policy)
                    eng=DualFleet(scenario,mode,**kwargs,reposition=Optimized(forecast,2.0) if policy=="reposition" else None)
                result=eng.run_dual(list(sample.requests),parcels)
                summarize(result)
                record=paired_account(result,eng,econ)
                ids={"case":case,"seed":seed,"policy":policy}
                counts=dict(sorted(getattr(eng,"actions",{}).items()))
                rows.append({"data_class":"simulated",**ids,"px_sha":px_sha,"parcel_sha":parcel_sha,
                             "actions":json.dumps(counts,sort_keys=True),**record})
                timings.append(ids|{"elapsed_ms":(perf_counter_ns()-started)/1e6})
                by_zone=defaultdict(Counter)
                for job in result.jobs.values():
                    by_zone[job.request.origin].update(requested=1,completed=int(job.outcome is Outcome.COMPLETED))
                zones.extend(ids|{"zone":zone,**count} for zone,count in sorted(by_zone.items()))
                if case=="base" and policy=="ive2" and seed in seeds[:8]:
                    if seed==seeds[0]:
                        trace.extend(ids|item for item in eng.log)
                    for entry in eng.log:
                        deliveries=[e for e in entry["actions"] if e["action"]["kind"]=="delivery"]
                        best={}
                        for e in deliveries:
                            action=e["action"]
                            parcel=eng.parcels[action["parcel"]].offer
                            key=parcel.merchant
                            rank=(action["physical"],e["passes"],e["value"])
                            if key not in best or rank>best[key][0]:
                                best[key]=(rank,e)
                        for zone,(_,e) in best.items():
                            map_rows.append(ids|{"zone":zone,"hour":entry["time"]//14400*4,
                                                    "physically_feasible":e["action"]["physical"],
                                                    "admissible":e["passes"],"value":e["value"],"risk":e["risk"],
                                                    "idle_survival":e["action"]["idle_probability"]})
                    policy_samples.append(landmarks(spells(result),result.scenario.horizon_seconds))
        print(f"Completed {case}",flush=True)
    tests=seeds[:8]
    verification={"fit_landmarks":nfit,"fit_cells":len(model.groups),
                  "matched_stay":calibration(model,[history(s) for s in tests]),
                  "surge_stay":calibration(model,[history(s,event=True,scale=1.22) for s in tests]),
                  "ive2_policy_shift":calibration(model,policy_samples)}
    return rows,timings,zones,trace,map_rows,verification


def map_cells(rows):
    cells=defaultdict(list)
    for row in rows:
        cells[row["zone"],row["hour"]].append(row)
    for (zone,hour), cell in sorted(cells.items()):
        feasible=[r for r in cell if r["physically_feasible"]]
        days=defaultdict(list)
        for r in feasible:
            days[r["seed"]].append(r["value"])
        means=[mean(values) for values in days.values()]
        delta=interval(means,91671) if len(means)>1 else {}
        lo,hi=delta.get("ci95_low"),delta.get("ci95_high")
        status=("infeasible" if not feasible else "uncertain" if lo is None or lo<=0<=hi else
                "defer" if hi<0 else "review")
        yield {"schema_version":2,"data_class":"simulated","merchant_zone":zone,"hour_block":hour,
               "tick_candidates":len(cell),"feasible_ticks":len(feasible),"days_with_quotes":len(days),
               "admissible_ticks":sum(r["admissible"] for r in cell),
               "mean_value":mean(means) if means else None,
               "mean_risk":mean(r["risk"] for r in feasible) if feasible else None,
               "mean_idle_survival":mean(r["idle_survival"] for r in feasible) if feasible else None,
               "value_ci95_low":lo,"value_ci95_high":hi,"screening_label":status}


def validate_design(design):
    splits=[set(spans(design[k])) for k in ("training_seeds","development_seeds","evaluation_seeds")]
    if any(len(s)<2 for s in splits) or any(splits[i]&splits[j] for i,j in ((0,1),(0,2),(1,2))):
        raise ValueError("Training, development and evaluation seeds must be disjoint")
    if len({c["id"] for c in design["cases"]})!=len(design["cases"]) or design["cases"][0]["id"]!="base":
        raise ValueError("Unique case identifiers including base as the first condition are required")
    if (design["tick_seconds"]<=0 or design["lookahead_seconds"]<=0
            or not 0<=design["max_incremental_risk"]<=1 or design["minimum_idle"]<1
            or design["minimum_nonparcel_gain"]<0
            or design["primary_completion_loss_pp"] not in design["completion_loss_pp"]):
        raise ValueError("Invalid policy thresholds")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"reports/phase45")
    parser.add_argument("--design",type=Path,default=ROOT/"configs/phase45/design.json")
    parser.add_argument("--development",action="store_true")
    args=parser.parse_args()
    if args.development and args.output==ROOT/"reports/phase45":
        parser.error("Development must write to a separate --output directory")
    spec=json.loads(args.design.read_text())
    validate_design(spec)
    phase4=json.loads((ROOT/"configs/phase4/benchmark.json").read_text())
    roads=json.loads((ROOT/"data/derived/phase3/od-miles.json").read_text())
    base=load_scenario(ROOT/"configs/phase3/west-la.json")
    base=replace(base,network=RoadNetwork(**vars(base.network),matrix=roads["miles"]))
    rows,timing,zone,trace,map_rows,cal=run(base,spec,phase4,args.development)
    effects,violations,pareto,outside=analyze(rows,spec)
    args.output.mkdir(parents=True,exist_ok=True)
    tables={"runs":rows,"timings":timing,"zones":zone,"paired_effects":effects,"service_risk":violations,
            "pareto":pareto,"outside_boundaries":outside,"idle_value_map":list(map_cells(map_rows))}
    for name,table in tables.items():
        if table:
            write_csv(args.output/(name+".csv"),table)
    trace_text="".join(json.dumps({"schema_version":2,"data_class":"simulated",**r},sort_keys=True)+"\n" for r in trace)
    (args.output/"decision_trace.jsonl.gz").write_bytes(gzip.compress(trace_text.encode(),mtime=0))
    receipt={"schema_version":1,"development":args.development,"data_class":"simulated",
             "runs":len(rows),"design_sha256":digest(spec),"phase4_settings_sha256":digest(phase4),
             "roads_sha256":roads["source_sha256"],"route_matrix_sha256":digest(roads["miles"]),
             "prediction_validation":cal}
    (args.output/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")


if __name__=="__main__":
    main()
