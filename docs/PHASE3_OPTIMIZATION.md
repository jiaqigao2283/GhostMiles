# Repositioning policy and integer optimization

All policies use the same Phase 2 earliest-pickup passenger dispatch. At each control tick the engine handles same-second passenger events, dispatches eligible passenger work, and suppresses idle relocations if any passenger remains queued. Repositioning is non-preemptible once under way. A move must arrive before demand close, fit within the distance cap, have a presently free parking slot, and leave energy for depot return and reserve. Sink capacity takes current parked and inbound reservations into account and does not count capacity released by concurrent departures. Forecast policies see current time, staged supply, free space, individually feasible moves and recent observed request origins, with no access to future requests, actual scenario demand parameters or future traffic.

## Policies

| Policy | Decision |
| --- | --- |
| Stay | Leave vehicles at current parking slots between jobs. Mandatory overflow parking and charging still occur. |
| Cruise | Shuffle feasible idle relocation edges with a separate seeded RNG. Greedily take disjoint movements up to the same global move budget and reserved parking capacities. |
| Demand | Rank destinations using expected requests in the next 30 minutes minus staged supply. Favor moves with an improved signal at destination. |
| Balance | Use relative forecast demand to allocate the number of currently staged vehicles. Allow moves out of integral-surplus zones into approximate deficits, scored against mileage. |
| Flow | Use the same relative staged-supply profile, and solve the optional constrained assignment jointly with distance, time and diminishing zone reward. |

A staged vehicle is currently parked or already holding a reserved staging slot. Inbound passenger drop-offs are excluded from the forecast of staged availability. No optimization policy can interrupt a passenger trip, bypass the charge queue, or reserve unavailable plugs. We compare alternatives that differ in idle control only.

## Rolling-horizon minimum-cost flow

Let \(I\) be idle vehicles, \(Z\) zones, \(o(i)\) vehicle origin, and \(E\subset I\times Z\) engine-vetted moves. At a tick, \(n_z\) is staged supply, \(f_z\) the count of genuinely free slots, \(\lambda_z\) predicted pickups, and \(g_z=(\sum_u n_u)\lambda_z/(\sum_u\lambda_u)-n_z\). Zero expected demand induces zero gaps.

Let binary \(x_{iz}\) choose an admissible repositioning move and binary \(y_{zk}\) fill the \(k\)-th optional marginal staging slot. Set \(L_z=\min(f_z,\max(0,\lceil g_z\rceil))\). The objective is

\[
\min_x\ \sum_{(i,z)\in E}(\alpha\,d_{iz}+0.04\,t_{iz})x_{iz}
       -\sum_{z\in Z}\sum_{k=1}^{L_z}(g_z-k+1)y_{zk},
\]

where \(d\) is road proxy miles, \(t\) is relocation travel time in minutes, and \(\alpha\) weights miles in synthetic coverage units. The time term is likewise in coverage units. The objective is a local surrogate, with no direct claim that a staging unit is a served request. Constraints are

- \(\sum_z x_{iz}\le1\) for each vehicle.
- \(\sum_{i:o(i)=z}\sum_w x_{iw}\le\max(0,\lfloor-g_z\rfloor)\) for each origin.
- \(\sum_i x_{iz}=\sum_{k=1}^{L_z}y_{zk}\) at each destination.
- \(\sum_{(i,z)\in E}x_{iz}\le K\), the move budget.

A no-move assignment is always feasible. A layered graph connects source → origin → vehicle → destination → sink. Each destination has unit-capacity sink arcs with decreasing staging reward. Integer capacities and unit augmentations give integral solutions without a MIP solver. Successive shortest residual paths allow previous choices to be reversed, with Bellman–Ford handling negative reward arcs. The search stops at budget or when no path has negative marginal cost within floating-point tolerance. Worst-case time is \(O(KVE)\) on the expanded residual graph, memory \(O(V+E)\). This is optimal for the fixed single-epoch surrogate and feasible edge set. The day-long stochastic control problem is not solved globally.

The exact solver uses a bounded feasible-edge count. A graph limit or unexpected numeric residual-chain failure triggers the feasible balancing heuristic with explicit fallback status. The engine independently rejects invalid plans. No-move is a valid optimal result. Objective coefficients, count of attempted solves, status counts, summed surrogate objective and observed timing are reported. Synthetic growth tests measure the graph in isolation from dispatch.

Developing several mileage penalties provides a trade-off axis. The development service screen and final two-dimensional empirical Pareto comparison operate on completion and empty miles. They are separate from the epoch-level objective. The surrogate admits no hard aggregate service guarantee.
