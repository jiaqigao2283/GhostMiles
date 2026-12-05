# GhostMiles 数据字典

来源是 [CPUC Quarterly Reporting](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting) 页面中的 Waymo Driverless Deployment 原始包及自 2025 年起应用的模板。下列名称以实际 CSV 列头为准，个别大小写与模板有出入。原始字段披露统计见 [audit.json](../reports/audit.json) 的 `fields_by_table`。

## Month-Level · 15 列

一行是该承运人无人驾驶商业客运的一个申报月。原始数字可能带有千位分隔符。

| 原始字段 | 类型／单位 | 含义 |
| --- | --- | --- |
| `TCPID` | 字符串 | 承运人标识 |
| `Year`、`Month` | 整数 | 报告年、月 |
| `TotalTrips` | 整数／单 | 完成的客运行程 |
| `TotalWaiting` | 数值／车小时 | 上一次乘客下车至接受下一单之间的车队累计时间，与乘客等待时长口径不同 |
| `TotalVMTPeriod1` | 数值／车辆英里 | 从上次行程结束到接受下一单之前的行驶里程，含空车待客时行驶及再定位 |
| `TotalVMTPeriod2` | 数值／车辆英里 | 接受乘客订单至到达乘客上车位置的行驶里程 |
| `TotalVMTPeriod3` | 数值／车辆英里 | 乘客上车至下车的行驶里程 |
| `TotalVMTZEV` | 数值／车辆英里 | 零排放车辆行驶里程总量 |
| `TotalPassengersCarried` | 整数／人次 | 乘客人次，排除公司员工及承包人员 |
| `TotalPMT` | 数值／人英里 | 乘客里程，以乘客人数乘以搭乘里程后加总 |
| `TotalWAVsAvail` | 整数／车 | 模板定义为报告到期时投入服务的无障碍车辆数，属于存量 |
| `TotalWAVsRequested` | 整数／单 | 无障碍车辆订单请求总数 |
| `TotalWAVsDeclinedUnavail` | 整数／单 | 因无车可用而未完成的无障碍车辆订单数 |
| `TotalWAVsFulfilled` | 整数／单 | 完成的无障碍车辆订单数 |

## Monthly Tract · 6 列

一行对应一个申报月中的一个运营设计域（ODD）普查区，以 `TCPID, Year, Month, Tract` 为键。

| 原始字段 | 类型／单位 | 含义 |
| --- | --- | --- |
| `TCPID`、`Year`、`Month` | 字符串、整数、整数 | 承运人和申报年月 |
| `Tract` | 11 位 GEOID 字符串 | 州 2 位、县 3 位、普查区 6 位。原始加州 ID 省略前导零，解析时补齐 |
| `TripsStart`、`TripsEnd` | 整数／单 | 区内上客、下客次数，公开版全部遮盖 |

模板要求申报 ODD 中的普查区，即使该区上下客次数为零。区表可用于覆盖审计。来源：[Census GEOID 规则](https://www.census.gov/programs-surveys/geography/guidance/geo-identifiers.html)。

## Trip-Level · 36 个具名字段

一行是公开申报的行程请求记录，包括未完成请求。以季度及源文件分片追溯。保留标识符的字符串含义。

| 原始字段 | 类型／单位 | 含义及可用性 |
| --- | --- | --- |
| `TCPID`、`RideID` | 字符串 | 承运人和行程标识。RideID 在模板中可关联同一共乘行程下多个 Waybill |
| `Waybill1`–`Waybill7` | 字符串 | 主要运单和共乘附加运单。本样本中仅第一运单适用 |
| `TripStartDate`、`TripAcceptDate`、`TripPickupDate`、`TripDropoffDate` | 日期时间 | 请求、接单、上客、下客时间，均遮盖 |
| `TripReqRequesterTract`、`TripReqRequesterZip` | 字符串 | 请求位置的普查区和邮编，均遮盖 |
| `TripFulfilled`、`ReasonUnfulfilled` | Y/N、字符串 | 请求是否完成，及未完成原因。原因只对未完成请求适用 |
| `VIN` | 字符串 | 车辆标识，遮盖 |
| `VehicleFuelType`、`VehicleWav` | 枚举、Y/N | 燃料类型和是否由无障碍车辆服务 |
| `NumberPassengers` | 整数／人 | 车辆乘客人数，排除公司员工或承包人员。零和 `NULL` 分开 |
| `VMTP1`、`VMTP2`、`VMTP3` | 数值／车辆英里 | 对应三个阶段的逐单里程，均遮盖 |
| `EVMT`、`PassengerMilesTraveled` | 数值／车辆英里、人英里 | 电动车行驶里程和乘客里程，均遮盖 |
| `PickupTract`、`DropoffTract`、`PickupZip`、`DropoffZip` | 字符串 | 上下客普查区和邮编，均遮盖 |
| `WAVReq`、`PoolRequest`、`SharedProvided`、`FaredRide` | Y/N 或缺失标记 | 是否申请无障碍车、申请或同意共乘、实际共乘和是否计费 |
| `RideIDMilesTraveledP23`、`RideIDMilesTraveledP3` | 数值／车辆英里 | 按 RideID 汇总的共乘 P2+P3 及 P3 里程，均遮盖 |

## 审计衍生字段与状态

| 衍生字段 | 含义 |
| --- | --- |
| `data_class` | `observed_regulatory_filing` 表示基于真实监管申报计算 |
| `quarter`、`month` | 原始报告季度及规范化年月 |
| `total_vmt`、`empty_vmt` | P1+P2+P3 和 P1+P2，单位车辆英里 |
| `empty_share`、`p1_share`、`p2_share` | 各自除以总 VMT，范围 0–1 |
| `empty_miles_per_completed_trip`、`p2_miles_per_completed_trip` | 空驶及接乘客里程各自除以当月完单量 |
| `county_fips`、`reported_tracts` | GEOID 前五位及该县当月申报普查区数 |
| `present`、`blank`、`redacted`、`not_applicable`、`other_missing` | 公开值、空白、遮盖、不适用和其他标记的计数。零计为公开值，公开值计数衡量披露情况。 |
| `monthly_totals` | 月表流量指标跨月合计。存量 `TotalWAVsAvail` 保留在月表。Decimal 在 JSON 中保存为十进制字符串。 |
