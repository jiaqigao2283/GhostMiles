# GhostMiles 决策记录

| 日期 | 决策 | 理由及影响 |
| --- | --- | --- |
| 2026-12-05 | 主样本取 2025Q1–2026Q3 的 CPUC Waymo 无人驾驶商业客运 | 自 2025-01-01 起应用同一代模板，七季连续。试点、有人驾驶申报及早期旧模板另行处理。 |
| 2026-12-05 | P1 与 P2 分开衡量，合计为客运口径空驶 | 待客或再定位与接乘客是两个不同阶段。项目空驶率以 P1+P2+P3 为分母，跨月按里程加权。 |
| 2026-12-05 | 保留披露状态 | 空白、监管公开版遮盖、不适用、其他缺失标记和公开值分别计数，数值零仍是公开值。 |
| 2026-12-05 | 基线以官方月表为准 | 逐单公开表主要用于核查披露和行数。以季度对比完单数，保留差异及解释边界。 |
| 2026-12-05 | 地理表用于申报覆盖核验 | GEOID 补回前导零再提取州县代码。ODD 覆盖和实际服务强度分别判断。 |
| 2026-12-05 | Phase 1 从分时客运／配送开始 | 公开配送公告可提供模式先例。需求、履约和调度参数需要单独建模或另找数据。 |

## Phase 1 decisions

- Use fixed-point integer storage for filed mileage and time. This retains source precision and reconciles summations before division.
- Materialize trip-shard and field summaries. This supports reproducible disclosure audits with a compact database and durable source references.
- Treat July 2026 as an observed change in declared coverage and use it as a sensitivity boundary. Use descriptive statistics without assuming independent months or an exogenous expansion.
