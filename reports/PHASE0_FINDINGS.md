# GhostMiles Phase 0 · 数据可行性研究

**截至 2026-12-05，建议进入 Phase 1。** 加州监管申报足以建立真实的月度空驶基线。客运调度和同车分时配送可以用该基线校准部分参数，再用模拟比较策略。验证实际节省、特定路线或双用途盈利需要更细的运营数据。

## 真实数据范围

主样本为 CPUC 发布的 Waymo 无人驾驶商业客运申报，从 **2025-01-01 到 2026-09-30**，共 21 个月。选择 2025 年起的同一代申报模板，保持统计口径。时间范围由发布窗口和月表中的年月确认。逐单时间全部遮盖，因此无法确定首末订单时间或按小时重建需求。加州以外的运营、测试车队、有人驾驶部署及 Pilot 项目均未纳入基线。各 ZIP 内的充电、事故与停滞等附件已列入清单，本阶段全量字段审计聚焦三张运营主表。 [CPUC 原始发布页](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting) · [下载清单](../data/real/sources.json)

| 核心表 | 全量审计范围 | 披露与质量 |
| --- | --- | --- |
| 月度运营 | 7 文件、21 行、15 列 | 315 个单元格都有值，覆盖全部预期月份。月表完单合计 22,686,943。三个阶段的里程之和与零排放车辆里程每月最大相差 0.01 英里。 |
| 月度普查区 | 7 文件、49,422 行、6 列 | 普查区标识和年月完整，无重复 tract-month。上下客次数两列各有 49,422 个遮盖值。 |
| 逐单 | 27 分片、23,872,536 行、36 个具名字段 | 22,686,943 行为完成、1,185,593 行未完成。按季度汇总的完成行数与月表完单数逐季完全一致。 |

逐单 **18 个字段全部遮盖**，包括四个时间戳、上下客及请求位置、车辆 VIN、逐单 P1/P2/P3、电动车里程和人英里等。乘客人数有 456,356 个 `NULL`（1.91%），计费标记有 3,460 个 `NULL`（0.0145%），承运人字段有 1 个遮盖值。附加运单 2–7 全部标记不适用。未完成原因列的 22,686,943 个空白与完单量吻合。2025Q4 的一个逐单分片有全空、无列名的尾列，审计确认整列为空后忽略。此审计检查列宽、披露状态、汇总对账及地理键，对逐单 ID 唯一性和请求真实性未作独立验证。 [完整审计](audit.json) · [字段说明](../docs/DATA_DICTIONARY.md)

## 地理覆盖

全期累计 **6,298 个不同普查区，覆盖加州 18 个县**。GEOID 根据 Census 规则补齐到 11 位并按前五位归县。模板要求申报运营设计域（ODD）内的普查区，即使该区上下客次数为零。覆盖扩大反映申报范围的变化，公开表无法确认各区何时开始接单、运营强度或具体行程。 [月度覆盖明细](county_month_coverage.csv) · [Census GEOID 规则](https://www.census.gov/programs-surveys/geography/guidance/geo-identifiers.html) · [Census 加州县代码](https://tigerweb.geo.census.gov/tigerwebmain/Files/acs26/tigerweb_acs26_county_ca.html)

| 首次见于样本 | 当月申报普查区 | 县 |
| --- | ---: | --- |
| 2025-01 | 1,496 | Los Angeles、San Francisco、San Mateo、Santa Clara |
| 2025-07 | 1,796 | 新增 Santa Cruz |
| 2026-07 | 6,298 | 新增 Alameda、Contra Costa、Marin、Napa、Orange、Riverside、Sacramento、San Bernardino、San Diego、Solano、Sonoma、Ventura、Yolo |

## 真实空驶基线

客运口径中 P1 为接单前的空车行驶，P2 为接单后驶往上客点，P3 为载客行驶。空驶率按 `Σ(P1+P2) / Σ(P1+P2+P3)` 计算。该比例衡量申报的行驶里程，车队时长、可插入配送的时窗与之各有不同。

| 指标 | 2025-01 至 2026-09 |
| --- | ---: |
| 总申报车辆里程 | 154,506,949.97 英里 |
| P1 待客行驶／再定位里程 | 47,118,114.87 英里（30.50%） |
| P2 接乘客里程 | 21,793,803.93 英里（14.11%） |
| P3 载客里程 | 85,595,031.17 英里（55.40%） |
| P1+P2 空驶里程 | **68,911,918.80 英里（44.60%）** |
| 每完成一单对应空驶里程 | 3.04 英里，其中 P2 为 0.96 英里 |

2025 全年空驶率为 45.06%，2026 年上半年为 42.04%，第三季度为 47.87%。第三季度同时出现申报地理覆盖扩大，聚合数据无法归因。全样本月度最低值为 2026 年 4 月的 40.71%，最高为 2025 年 1 月的 53.05%。 [月度里程与计算结果](monthly_vmt.csv)

## 研究可行性

| 研究目标 | Phase 0 判断 | 下一步 |
| --- | --- | --- |
| 量化空驶负担和变化 | 可用真实数据完成月度描述及 P1/P2 拆分 | 用按期加权指标作为校准目标，保留覆盖变化的断点 |
| 比较客运派单和再定位 | 可以做有真实聚合基线的模拟。公开数据缺少 OD、时段需求、可派车辆状态及车辆级轨迹，无法重放 Waymo 调度 | 在单一模拟都市区比较最近车与再定位策略。同一需求样本下评估空驶、总里程、等待和完单 |
| 比较客运与末端配送共用车队 | 模式已有真实先例。Waymo 在 Metro Phoenix 公开推出 Uber Eats 和 DoorDash 配送。所审计的加州客运报告无法给出配送订单、接货空驶、履约时间窗、同车切换或额外运营成本 | 先模拟分时切换，把客运服务作为约束。独立跟踪接货空驶、载货、交接和总里程。实证阶段再找同一区域、同一时段口径的需求及车队状态 |

Waymo Safety Impact Data Hub 用于安全暴露与事故率分析。Waymo Open Dataset 主要提供感知、运动预测和端到端驾驶样本。这两类官方资源作为来源筛查背景，基线只使用 CPUC 运营报表。Phoenix 配送公告作为模式先例，证据范围与加州客运数据分开。 [Waymo Safety Impact](https://waymo.com/safety/impact/) · [Waymo Open Dataset](https://waymo.com/open/) · [Waymo Uber Eats 公告](https://waymo.com/blog/2024/04/phoenix-residents-can-now-experience-uber-eats-delivery-with-the-waymo/) · [Waymo DoorDash 上线公告](https://waymo.com/blog/shorts/waymo-delivery-is-live-on-doordash-in-phoenix/)

真实数据和计算结果标识为 `observed_regulatory_filing`。Phase 0 未生成模拟数据。Phase 1 的合成请求、轨迹和策略结果使用 `simulated` 标识及单独目录。 [Phase 1 交付与验收](../docs/ROADMAP.md)
