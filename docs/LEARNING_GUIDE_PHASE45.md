# Learning guide · Explain IVE 2.0 from first principles

## Suggested study order

1. **Python and simulation.** Learn dataclasses, enums, priority queues, and deterministic random generators. Walk through `Simulation.run`, `DualFleet.handle`, and `Engine.dispatch`. The heap stores future events. At a time stamp, apply events, run ordinary passenger dispatch, and only then consider one optional action. A vehicle traveling with cargo cannot accept another request. Use a toy trace to account for one pickup and a failed return.
2. **SQL and data grains.** Inspect `monthly_metrics` in the Phase 1 SQLite database. A month of reported California totals is a different grain from a synthetic request or simulation day. Use `SELECT sum(empty_centimiles)*1.0/sum(total_centimiles) FROM monthly_metrics;` to reproduce the 44.60% result. Ask why the average of monthly percentages may differ.
3. **Statistics and prediction.** Learn CDFs, conditional probability, Bernoulli scoring, administrative censoring and train/test separation. If F(t) describes remaining idle time, 1−F(t−) is the chance of reaching time t. A right-censored record cannot automatically be labeled as a failure. The Phase 4.5 landmark model instead restricts the evaluation clock to times with complete 40-minute administrative support and top-codes longer durations.
4. **Operations research.** Learn feasibility constraints, objective functions and marginal value. In `policy.score`, if demand is N and capacity is n, changing n to n−1 increases unmet demand by one precisely when N ≥ n. Multiplying that probability by an assumed ride margin gives a usable opportunity proxy. Add a possible destination gain and direct fee/cost, enforce capacity and then compare to the zero-valued stay action. The model chooses one action and has no knowledge of future realized requests.
5. **Counterfactual economics.** Read one paired day in the run CSV. Use identical exogenous demand hashes to ensure matching. Reconstruct system miles from occupied, cargo and completely empty legs. Subtract simulated passenger-only contribution. Do not subtract a quote-time estimate for lost receipts again. In the external sensitivity, subtract outside miles per displaced order times internal completions. This assumption is separate from observed mileage.
6. **Uncertainty.** Estimate one policy-minus-baseline difference per independent day. Resample days with replacement for paired intervals. Daily threshold violations are binary and use Wilson intervals. Hundreds of correlated trips in a day do not create hundreds of independent days.

## Why these algorithms

An empirical distribution exposes which time and geographic cells support a prediction and is easy to test. Shrinkage handles sparse cells without a neural model. Full stochastic dynamic programming would require a calibrated state transition and a much larger search. Bounded one-step enumeration supports exact review of the considered candidates while maintaining explicit physical and risk checks. It also makes negative results explainable.

## Trace exercises

- Run the documented development CLI to a fresh path. Use `gzip -dc path/to/decision_trace.jsonl.gz | head -n 1` to inspect the schema. Find a tick with rejected high-fee delivery and identify the reason. Explain why positive expected cash is insufficient.
- Use the Phase 4 included tests to force recipient failure. How do the cargo, empty and traction ledgers change? Change a curb slot limit and check that simultaneous reservations remain serialized.
- Set an absurdly low battery reserve only in a local test fixture. Predict which option appears feasible and which test detects an actual reserve violation. Restore the fixture.
- Verify that the six ablations use the same passenger and parcel hashes as Stay for the same case and seed. Change a hash in a scratch copy and test that comparison fails closed.
- Compare the paired uncertainty around relative daily contributions with the Wilson interval around the threshold violation rate. Explain why greater mean completion can coexist with a nonzero breach rate.

## Interview questions

1. Why is a Poisson tail a marginal lost-demand approximation here?
2. What distinguishes a censored episode from a complete episode, and why use landmarks?
3. Why is `stay` in the action set when all other paths are technically feasible?
4. How can passenger-empty mileage rise even if cargo-carrying mileage rises?
5. What does running paired counterfactual scenarios identify, and what cannot be attributed to one parcel?
6. Why might a richer controller lose to a single-action baseline?
7. Where would empirical one-way rules, travel times, and handoff distributions enter?

Further study: Kaplan–Meier and competing risks, pickup-and-delivery time windows, approximate dynamic programming, geographic equilibrium, causal inference under policy-induced data, and transport cost/allocation models. Read [the formulation](IVE_V2_FORMULATION.md) with the small tests before attempting richer policies.
