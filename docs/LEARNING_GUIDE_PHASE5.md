# Learning guide · An evidence-driven research agent

An agent chooses and carries out actions in a loop. In this project the interpreter turns a question into an intent, a planner selects a bounded experiment, and tools execute real local research. The agent then checks evidence and either reports the result or runs one justified, separate follow-up. Its offline interpreter is rules-based.

## Read the code in this order

1. **Type and validate.** SimulationInput in contracts.py is a dataclass. Read how it rejects invalid fleet size, duplicate seeds and unknown policy names. A schema defines what crosses a boundary.
2. **Call tools.** ResearchTools.historical performs a fixed prepared SQL query, whereas ResearchTools.simulate constructs a scenario and calls GhostMiles vehicle and parcel engines. A question never becomes SQL or executable code.
3. **Plan and run.** Follow build in planning.py and execute in service.py. Look for objective, scenario, independent variables, seeds, run budget, stopping rule and review. A follow-up is separate from the original evidence and cannot silently change its thresholds.
4. **Remember.** Registry separates jobs from reusable tool receipts. The same pinned input can produce one receipt shared by different jobs. Changes to source files or the runtime change the computation key.
5. **Swap interpreters.** RulesProvider and AdapterProvider have one return type. A future model can interpret natural-language intent without receiving access to the SQLite writer or control over a simulator.
6. **Ground a claim.** Open an exported JSON bundle. Trace the estimate, units, baseline and interval back to the receipt and input hashes. The validator reconstructs claims and checks pairing and statistics. A hash by itself does not prove who produced the report.
7. **Evaluate the agent.** Compare named acceptance cases, test rejections, and full independent replay. A safe rejection is a desired outcome for some inputs. Success on explicit workflow cases cannot establish general language reasoning.

## Exercises

- Reproduce the historical CPUC empty-mile fraction and explain why you divide after summing miles rather than average monthly percentages.
- Run two paraphrases that generate the same plan. Compare evidence receipt IDs and look for a cache hit in the second job's trace.
- Submit a fresh job, cancel it and then attempt execution. Explain why a canceled cohort cannot be included in a paired bootstrap.
- Edit the interval or unit in a scratch copy of a bundle and verify that the validator rejects it.
- Compare the demand shock sample's served-only wait with all-request resolution. Explain why an expired request contributes to only one measure.
- Sketch a new safe analytical tool. Specify its input range, maximum budget, evidence class, output units, error behavior and comparison baseline.

## Interview questions

What makes this agent different from a chatbot? How can an LLM improve interpretation without granting new permissions? When does a cache become stale? Why must paired datasets share exogenous input hashes? What is the difference between a timing budget and an operating-system sandbox? What evidence would be required for a production service-protection claim?
