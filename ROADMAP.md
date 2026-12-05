# GhostMiles 路线图

## Phase 0 · 数据可行性

固定连续季度的官方客运申报数据，审计公开粒度和缺失情况，建立真实空驶基线，明确客运与配送研究分别需要的证据。

## Phase 1 · 真实基线与模拟验证

1. 固定真实参考。按月保留 P1、P2、P3、完单量、每单空驶里程和里程加权空驶率。优先用 2025 校准，2026 年数据只用于比较聚合量及做分期敏感性检查，单独标记第三季度申报覆盖扩张。
2. 建立最小可复跑的离散事件模拟。先做一个都市区、分区路网或距离矩阵和合成乘客请求。根据明确的假设生成配送请求、承诺时间窗及取送服务时间。保留相同的需求样本、随机种子、车队和充电约束以比较策略。
3. 比较三种策略。客运优先的最近车基线、客运加空车再定位、带客运服务约束的分时配送。配送实验先做同车分时切换，不安排乘客和货物同时搭载。
4. 以乘客等待 P50/P95、完成率、配送准时率、总 VMT、乘客空载 VMT 和客货均空载 VMT 衡量结果。分别报告配送载货里程和接货空驶里程，检查新增配送是否导致总里程上升。对配送需求、交接时间、绕行和车队规模做敏感性分析。

**交付验收**：提供固定种子与可重放情景，分别产出真实基线及模拟评估，公开校准误差与服务质量权衡。任何收益只对应具体模拟场景。

## Phase 2 · 外部验证与试点条件

寻求同一区域的匿名或聚合小时级客运 OD、空车移动或可用状态、配送 OD 和时间窗。拿到合规且可比的数据后做样本外校准，评估停靠交接、清洁及充电成本，再判断是否具备真实运营试点条件。

## Development milestones

- Phase 1, data intelligence and research foundation, complete. The independent ingestion, database, analysis, and validation results are described in [Phase 1 findings](reports/PHASE1_FINDINGS.md).
- Phase 2, an extensible passenger operations simulator for a synthetic UCLA and West Los Angeles scenario. The strategy comparisons and external validation in the original plan remain future research.
