# GhostMiles

GhostMiles 研究无人驾驶车队的空驶优化，并评估车辆在不同时段切换客运和末端配送的潜力。Phase 0 使用 Waymo 向 California Public Utilities Commission（CPUC）申报的无人驾驶商业客运公开报告，建立可复跑的真实数据基线。

## 从这里开始

- [Phase 0 研究报告](reports/PHASE0_FINDINGS.md)给出覆盖范围、审计结果和研究可行性。
- [数据字典](docs/DATA_DICTIONARY.md)解释三张核心原始表及衍生字段。
- [来源清单](data/real/sources.json)记录七个原始季度包和监管模板的官方 URL、字节数及 SHA-256。
- [路线图](ROADMAP.md)、[进度](PROGRESS.md)和[决策记录](DECISIONS.md)用于衔接下一阶段。

## 复跑审计

在项目根目录使用 Python 3.9 或以上版本。程序仅依赖 Python 标准库。

```sh
python3 scripts/audit_cpuc.py
```

缺少本地原始文件时，可从 CPUC 重新下载并校验固定版本。

```sh
python3 scripts/audit_cpuc.py --download
```

原始下载约 294 MiB。程序直接读取 ZIP，逐批扫描三类核心 CSV，无需将数 GB 的逐单表解压到磁盘。通过 `--workers 1` 可降低并行资源用量。源内容哈希变化时程序报错，更新版本需先核对官方修订，再更新清单。

## 项目结构

| 路径 | 内容 |
| --- | --- |
| `data/real/raw/cpuc/` | 未修改的 CPUC 原始报告和模板 |
| `data/real/sources.json` | 数据来源、下载日期和校验值 |
| `data/simulated/` | Phase 1 模拟数据的预留位置及标记约定 |
| `scripts/audit_cpuc.py` | 数据下载、核验、画像和指标计算 |
| `docs/DATA_DICTIONARY.md` | 项目数据字典 |
| `reports/audit.json` | 全部 ZIP 成员清单、核心表逐文件和逐字段统计、季度对账 |
| `reports/monthly_vmt.csv` | CPUC 月度真实基线及衍生指标 |
| `reports/county_month_coverage.csv` | 按月和县统计申报的普查区覆盖 |
| `reports/PHASE0_FINDINGS.md` | Phase 0 研究结论和证据边界 |

真实申报衍生表附有 `data_class=observed_regulatory_filing`。Phase 0 没有生成模拟记录。研究使用公开下载，本地执行。

## Phase 1 · Analytical database

Run from the repository root with Python 3.12. The analytical database and automated tests use the standard library. For static figures, install the pinned visualization dependencies.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-viz.txt
.venv/bin/python -m ghostmiles.ingest
.venv/bin/python -m ghostmiles.analysis
.venv/bin/python -m unittest discover -s tests -v
```

The ingester verifies the pinned files directly. Use the Phase 0 download command if those are missing. The default database location is `data/derived/ghostmiles.sqlite`. It is generated locally and excluded from Git. See the [database documentation](docs/ANALYTICAL_DATABASE.md), [SQL examples](sql/research.sql), and [Phase 1 findings](reports/PHASE1_FINDINGS.md).
