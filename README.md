# GhostMiles

用公开的 Waymo 监管申报研究乘客空载里程、总里程与完成行程数随时间的变化。适合学习从原始文件清洗、SQLite 查询到交互分析的完整流程。

数据来自 CPUC Waymo Driverless Deployment 公开季度发布文件。固定来源、下载地址和校验信息见 `data/real/sources.json`。空载里程包括接单前和接客途中里程。数据为汇总申报，相关性不能说明因果关系。

## 目录

- `data/real/` 保存真实源文件与来源清单。
- `data/derived/ghostmiles.sqlite` 保存清洗后的数据库。`photo-preview/` 保存 Overview 使用的照片。
- `ghostmiles/ingest.py` 处理缺失、隐去值、数值校验并建立数据库。
- `ghostmiles/analysis.py` 导出描述统计和图表。`ghostmiles/dashboard.py` 使用 Pandas 汇总当前页面数据，并保留 Python 回归计算。
- `ghostmiles/web/` 提供本地只读 API 与网页服务器。
- `web/` 保存 Overview 和 Data Analysis 的界面、样式与资源。
- `sql/` 保存建表语句和分析查询。`configs/` 保存县级参考数据。
- `scripts/audit_cpuc.py` 核查源文件。`reports/` 保存真实数据核查与分析结果。
- `docs/` 说明字段和数据库。`tests/` 验证数据清洗与汇总。

## 启动

在项目目录安装分析依赖并启动本地服务。

```sh
.venv/bin/python -m pip install -r requirements-analysis.txt
.venv/bin/python -m ghostmiles.web
```

打开 http://127.0.0.1:8766/ 。Overview 展示真实数据概览与趋势，Data Analysis 提供时间范围筛选、关键指标、历史趋势、绝对里程构成、描述性回归和下载。期间比较与旧页面保存在 `archive/data-analysis-before-v1-simplification/`。

## 重现数据流程

```sh
.venv/bin/python scripts/audit_cpuc.py
.venv/bin/python -m ghostmiles.ingest
.venv/bin/python -m ghostmiles.analysis --skip-figures
sqlite3 data/derived/ghostmiles.sqlite < sql/research.sql
.venv/bin/python -m unittest discover -s tests -v
```

原始文件已保留。源文件缺失时，可用 `scripts/audit_cpuc.py --download` 按固定清单重新获取。可选静态报告绘图使用原有 `requirements-viz.txt` 中的依赖。
