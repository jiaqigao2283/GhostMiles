# GhostMiles 进度

## 2026-12-05 · Phase 0 完成

- 从 CPUC 下载七个 Waymo 商业客运申报包及官方模板，保存下载链接和 SHA-256。
- 全量扫描 27 个逐单分片，以及各七张月表和普查区表。生成字段披露统计、覆盖清单、空驶基线及季度完单对账。
- 完成数据字典与可行性判断。准备进入 Phase 1，先比较客运调度和分时配送的模拟策略。
- 真实调度效果及配送收益仍待样本外数据验证。当前覆盖证据仅到申报 ODD，分区需求频次和客货衔接参数需要另找数据。

[研究结果](reports/PHASE0_FINDINGS.md) · [下一阶段](ROADMAP.md)

## 2026-12-05 · Phase 1 complete

- Established a local Phase 0 checkpoint and independently reproduced the filed monthly, geographic, and trip-level disclosure results.
- Built and tested the SQLite data pipeline and longitudinal analysis. See [Phase 1 findings](reports/PHASE1_FINDINGS.md).
