"""Paired sequential passenger-parcel experiments with fixed exogenous streams."""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, replace
import json
from math import fsum, sqrt
from pathlib import Path
from random import Random
from statistics import mean
from time import perf_counter_ns

from ghostmiles.ingest import ROOT
from ghostmiles.phase3.demand import split_models, synthetic_day
from ghostmiles.phase3.evaluate import digest, interval, write_csv
from ghostmiles.phase3.flow import Optimized
from ghostmiles.phase3.measurement import measure, quantile
from ghostmiles.phase3.routing import RoadNetwork
from ghostmiles.simulation.config import load_scenario
from ghostmiles.simulation.engine import Simulation
from ghostmiles.simulation.metrics import summarize
from ghostmiles.simulation.model import Outcome, Purpose

from .engine import DualFleet
from .model import Economic, Offer, ParcelOutcome as O, ServiceDraw
from .survival import Availability, spells, validate

POLICIES = (
    "stay", "reposition", "dedicated", "offpeak", "greedy", "opportunity", "ive",
    "no_opportunity", "no_adaptive", "no_idle", "no_uncertainty",
)
FIELDS = ("total_miles","completely_empty_miles","served_rate","wait_p95_served_s",
          "resolution_mean_s","contribution","traction_kwh","parcel_service_rate")


def parcel_stream(base, seed, options, spec):
    """Draw OD, arrival and private service outcomes before any dispatch."""
    rng = Random(seed ^ 0x872540B4)
    scale = options.get("delivery_scale",1)
    if not scale:
        return []
    hourly = spec["parcel_hourly"]*scale
    start, end = 8*3600, 22*3600
    clock = float(start)
    output = []
    while True:
        clock += rng.expovariate(hourly/3600)
        if clock >= end:
            return output
        offer_id = len(output)
        arrival = int(clock)
        merchant = rng.choices(("village","sawtelle","century","culver_city"),weights=(4,3,2,2))[0]
        destinations = [z for z in base.network.zones if z != merchant]
        mode = options.get("distance")
        if mode:
            destinations.sort(key=lambda z:base.network.distance(merchant,z))
            destinations = destinations[:4] if mode=="short" else destinations[-4:]
        recipient = rng.choice(destinations)
        handling = options.get("handling",1)
        actual_fail = options.get("failure",spec["actual_failure_per_stop"])
        offer = Offer(offer_id,arrival,merchant,recipient,arrival+rng.randint(0,420),
                      arrival+1800,arrival+rng.randint(300,1200),arrival+3600,
                      rng.choice((8,15,25,45,70)),options.get("revenue",spec["revenue"]),handling)
        # Uniform stop durations include an independent delayed handoff tail.
        def stop(a,b):
            duration = rng.randint(a,b)+(rng.randint(300,780) if rng.random()<0.10 else 0)
            return round(duration*handling)
        draw = ServiceDraw(stop(90,300),stop(90,300),stop(90,180),
                           rng.random()<actual_fail,rng.random()<actual_fail,
                           arrival+rng.randint(180,1200) if rng.random()<0.07 else None)
        output.append((offer,draw))


def paired_account(result, engine, economics):
    """Finalize system-mile and contribution ledgers without charging forecast risks again."""
    metrics = measure(result)
    cargo = fsum(leg.miles for leg in result.ledger.legs if leg.purpose in {Purpose.CARGO,Purpose.CARGO_RETURN})
    parcel_pickup = fsum(leg.miles for leg in result.ledger.legs if leg.purpose is Purpose.PARCEL_PICKUP)
    counts = Counter(p.outcome for p in engine.parcels.values())
    delivered = counts[O.COMPLETED]
    failure = counts[O.RECIPIENT_FAILED]+counts[O.MERCHANT_FAILED]+counts[O.LATE_RETURN]
    offered = len(engine.parcels)
    unserved = offered-delivered
    started = delivered+failure
    handling_cost = engine.handling_seconds/3600*economics.parcel_handling_per_hour
    switching_cost = started*economics.switch_cost
    penalty = failure*economics.failure_cost
    outsourcing = unserved*economics.outsourcing_cost
    parcel_revenue = fsum(p.offer.revenue for p in engine.parcels.values() if p.outcome is O.COMPLETED)
    pax_revenue = metrics["completed_trips"]*economics.fare
    c_empty = metrics["total_miles"]-metrics["passenger_miles"]-cargo
    if abs(metrics["empty_miles"]-cargo-c_empty)>1e-7 or c_empty< -1e-7 or sum(counts.values()) != offered:
        raise RuntimeError("System mileage or parcel identity failed")
    return metrics | {
        "passenger_empty_miles":metrics["empty_miles"],"completely_empty_miles":c_empty,
        "completely_empty_ratio":c_empty/metrics["total_miles"] if metrics["total_miles"] else None,
        "delivery_pickup_miles":parcel_pickup,"cargo_miles":cargo,
        "cargo_return_miles":fsum(leg.miles for leg in result.ledger.legs if leg.purpose is Purpose.CARGO_RETURN),
        "cargo_travel_utilization":fsum(leg.arrive-leg.depart for leg in result.ledger.legs
                                       if leg.purpose in {Purpose.CARGO,Purpose.CARGO_RETURN})/3600/metrics["fleet_hours"],
        "parcels_offered":offered,"parcels_delivered":delivered,"parcels_unserved":unserved,
        "parcels_failed":failure,"parcels_canceled":counts[O.CANCELED],"parcels_expired":counts[O.EXPIRED],
        "parcel_service_rate":delivered/offered if offered else None,"parcel_revenue":parcel_revenue,
        "passenger_revenue":pax_revenue,"additional_parcel_cost":handling_cost+switching_cost+penalty,
        "outside_service_penalty":outsourcing,
        "contribution":pax_revenue + parcel_revenue - metrics["estimated_cost"] -
        handling_cost-switching_cost-penalty-outsourcing,
    }


def variants(base, options):
    """Change only declared scenario parameters; directional stress is synthetic."""
    speed = options.get("speed",1)
    matrix = base.network.matrix
    if options.get("directional_proxy"):
        matrix = {
            a:{b:value*(1.20 if base.network.zones[b].longitude>base.network.zones[a].longitude else 1.06)
               for b,value in row.items()} for a,row in matrix.items()
        }
    windows = tuple(replace(w,od_weights=tuple(
        (a,b,n*options.get("campus_weight",1) if a=="campus" else n) for a,b,n in w.od_weights
    )) for w in base.windows)
    return replace(base,windows=windows,network=replace(base.network,matrix=matrix,
                      mph_by_hour=tuple(m*speed for m in base.network.mph_by_hour)),
                   fleet=replace(base.fleet,vehicles=options.get("vehicles",base.fleet.vehicles)),
                   costs=replace(base.costs,nonenergy_mile=options.get("mile_cost",base.costs.nonenergy_mile),
                                 electricity_kwh=options.get("electricity",base.costs.electricity_kwh)),
                   energy=replace(base.energy,chargers=options.get("chargers",base.energy.chargers),
                                  capacity_kwh=options.get("capacity",base.energy.capacity_kwh),
                                  target_kwh=options.get("target",base.energy.target_kwh)))


def make_models(base, spec):
    forecasts, _ = split_models(base)
    def replay(seed, scale=1,event=False):
        day = synthetic_day(base,seed,weekend=False,scale=scale,event=event,dispersion=10)
        return spells(Simulation(base).run(list(day.requests)))
    data = [s for seed in range(52000,52000+spec["survival_train_days"]) for s in replay(seed)]
    fitted = Availability.fit(data)
    cases = {"matched":(1,False),"surge":(1.3,True)}
    diagnostics = {
        name:validate(fitted,[replay(seed,scale,event) for seed in range(53000,53008)])
        for name,(scale,event) in cases.items()
    }
    return forecasts,fitted,{"train_spells":len(data),"local_curves":len(fitted.local),**diagnostics}


def spec_validation(spec):
    if len({x["id"] for x in spec["scenarios"]})!=len(spec["scenarios"]):
        raise ValueError("Scenario IDs must be unique")
    if spec["replications"]<2 or spec["first_seed"]<54000:
        raise ValueError("Evaluation must be independent of forecast and survival fitting")


def benchmark(base, spec):
    spec_validation(spec)
    models, availability, calibration = make_models(base,spec)
    results, timings, zone_rows, map_rows = [], [], [], []
    for options in spec["scenarios"]:
        name = options["id"]
        scenario = variants(base,options)
        selected = POLICIES if name=="base" else ("stay","dedicated","greedy","ive")
        econ = replace(Economic(**spec["economics"]),max_risk=options.get("risk",spec["economics"]["max_risk"]))
        forecast = models[options.get("forecast","adaptive")]
        for seed in range(spec["first_seed"],spec["first_seed"]+spec["replications"]):
            day = synthetic_day(scenario,seed,weekend=False,scale=options.get("passenger_scale",1),
                                event=options.get("surprise",False))
            parcels = parcel_stream(scenario,seed,options,spec)
            px_hash = digest([asdict(r) for r in day.requests])
            del_hash = digest([(asdict(p),asdict(draw)) for p,draw in parcels])
            baseline = None
            for policy in selected:
                start = perf_counter_ns()
                engine = DualFleet(scenario,"baseline" if policy in {"stay","reposition"} else policy,
                                   weekend=day.weekend,forecast=forecast,availability=availability,economics=econ,
                                   reposition=Optimized(forecast,2.0) if policy=="reposition" else None)
                result = engine.run_dual(list(day.requests),parcels)
                summarize(result)
                row = paired_account(result,engine,econ)
                if baseline is None:
                    baseline = row
                row["completion_loss_pp"] = 100*(baseline["served_rate"]-row["served_rate"])
                row["resolution_increase_s"] = row["resolution_mean_s"]-baseline["resolution_mean_s"]
                row["service_violation"] = (row["completion_loss_pp"]>spec["max_completion_loss_pp"]
                                            or row["resolution_increase_s"]>spec["max_resolution_increase_s"])
                row["incremental_system_miles"] = row["total_miles"]-baseline["total_miles"]
                row["incremental_contribution"] = row["contribution"]-baseline["contribution"]
                row["realized_break_even_revenue"] = (
                    (row["parcel_revenue"]-row["incremental_contribution"])/row["parcels_delivered"]
                    if row["parcels_delivered"] else None
                )
                ids = {"scenario":name,"seed":seed,"policy":policy}
                results.append({"data_class":"simulated",**ids,"passenger_sha256":px_hash,"parcel_sha256":del_hash,**row})
                timings.append(ids | {"elapsed_ms":(perf_counter_ns()-start)/1e6,"quote_count":len(engine.quotes)})
                per_zone = defaultdict(Counter)
                for job in result.jobs.values():
                    per_zone[job.request.origin].update(requested=1,completed=int(job.outcome is Outcome.COMPLETED))
                zone_rows.extend(ids | {"zone":zone,**counts} for zone,counts in sorted(per_zone.items()))
                if name=="base" and policy=="ive":
                    # First feasible quote per offer at decision time. Keep the quoted
                    # vehicle zone separate from the merchant when grouping opportunities.
                    first = {}
                    for quote in engine.quotes:
                        first.setdefault(quote["offer"],quote)
                    for oid, parcel in engine.parcels.items():
                        quote = first.get(oid)
                        map_rows.append({
                            "merchant_zone":parcel.offer.merchant,"hour_block":4*(parcel.offer.arrival//14400),
                            "seed":seed,"quoted":bool(quote),"served":parcel.outcome==O.COMPLETED,
                            "idle":quote["idle_count"] if quote else None,"vehicle_zone":quote["zone"] if quote else "",
                            "duration_s":quote["duration_s"] if quote else None,
                            "restricted_idle_s":(
                                300*sum(availability.probability(quote["zone"],quote["parked_since"],quote["time"], t)
                                        for t in range(150,3600,300)) if quote else None),
                            "survival":quote["survival"] if quote else None,"risk":quote["risk"] if quote else None,
                            "break_even":quote["break_even"] if quote else None,"value":quote["value"] if quote else None,
                        })
        print(f"Completed {name}",flush=True)
    return results,timings,zone_rows,map_rows,calibration


def comparisons(rows):
    groups = defaultdict(dict)
    for row in rows:
        groups[row["scenario"],row["policy"]][row["seed"]] = row
    for (scenario,policy), runs in groups.items():
        if policy=="stay":
            continue
        paired = groups[scenario,"stay"]
        if set(runs)!=set(paired) or any(
            any(row[k]!=paired[s][k] for k in ("passenger_sha256","parcel_sha256"))
            for s,row in runs.items()
        ):
            raise RuntimeError("Exogenous cohort mismatch")
        for field in FIELDS:
            delta = [row[field]-paired[s][field] for s,row in runs.items()
                     if row[field] is not None and paired[s][field] is not None]
            if len(delta)>1:
                yield {"scenario":scenario,"policy":policy,"metric":field,**interval(delta,81800)}


def idle_map(rows, zones):
    groups = defaultdict(list)
    for row in rows:
        groups[row["merchant_zone"],row["hour_block"]].append(row)
    for zone in zones:
        for hour in (8,12,16,20):
            groups[zone,hour]
    for (zone,hour), rows in sorted(groups.items()):
        quoted = [r for r in rows if r["quoted"]]
        fields = ("idle","duration_s","restricted_idle_s","survival","risk","break_even","value")
        summary = {f"mean_{f}":mean(r[f] for r in quoted) if quoted else None for f in fields}
        daily = defaultdict(list)
        for r in quoted:
            daily[r["seed"]].append(r["value"])
        day_means = [mean(v) for v in daily.values()]
        uncertainty = interval(day_means,81801) if len(day_means)>1 else {}
        lo,hi = uncertainty.get("ci95_low"),uncertainty.get("ci95_high")
        if not rows:
            action = "no_synthetic_offers"
        elif not quoted:
            action = "infeasible_in_sample"
        elif lo is None or lo<=0<=hi:
            action = "uncertain"
        elif hi<0:
            action = "defer"
        elif summary["mean_risk"]>0.68 or lo<1:
            action = "marginal_review"
        else:
            action = "screen_candidate"
        yield {"schema_version":1,"data_class":"simulated","merchant_zone":zone,"hour_block":hour,
               "offered":len(rows),"quoted":len(quoted),"completed":sum(r["served"] for r in rows),
               "days_with_quotes":len(day_means),**summary,"value_ci95_low":lo,"value_ci95_high":hi,"action":action}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec",type=Path,default=ROOT/"configs/phase4/benchmark.json")
    parser.add_argument("--roads",type=Path,default=ROOT/"data/derived/phase3/od-miles.json")
    parser.add_argument("--output",type=Path,default=ROOT/"reports/phase4")
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text())
    base = load_scenario(ROOT/"configs/phase3/west-la.json")
    roads = json.loads(args.roads.read_text())
    base = replace(base,network=RoadNetwork(**vars(base.network),matrix=roads["miles"]))
    rows,times,zones,quotes,calibration = benchmark(base,spec)
    args.output.mkdir(parents=True,exist_ok=True)
    for name,data in {
        "runs":rows,"timings":times,"service_by_zone":zones,"first_quotes":quotes,
        "paired_effects":list(comparisons(rows)),"idle_value_map":list(idle_map(quotes,base.network.zones)),
    }.items():
        write_csv(args.output/(name+".csv"),data)
    receipt = {"schema_version":1,"data_class":"simulated","spec_sha256":digest(spec),
               "road_sha256":roads["source_sha256"],"matrix_sha256":digest(roads["miles"]),
               "runs":len(rows),"survival":calibration}
    (args.output/"receipt.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
