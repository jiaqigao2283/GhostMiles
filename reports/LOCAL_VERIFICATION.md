# GhostMiles 本地验证报告

验证日期：2026-12-15（America/Los_Angeles）。实施前 Git 检查点：`63aa9b8`。

本次保留原生 JavaScript、SVG 图表、全局筛选和 Python 统计。没有上传、发布或引入网页运行时库。

## 测试结果

- Playwright 1.66.0，Chromium 160.0.8195.19、Firefox 162.0、WebKit 27.2，69 项跨浏览器质量检查全部通过。
- 三个浏览器分别通过全部 259 种期间范围（231 种月度、28 种季度），以及每个范围的四项历史指标。覆盖快捷选择、模式切换、最新请求优先、失败恢复、键盘、下载和单期回归抑制。
- 两页均检查 320、390、768、1440px，明暗模式；另检查 200% 文字放大、触控、悬停与锁定、对话框背景隔离和关闭后的焦点恢复。
- 使用 Lighthouse 自带的 axe-core 4.14.1 做开发期自动无障碍扫描；最终测试未发现所选 WCAG A/AA 规则及最佳实践规则违规。
- 12 项 Python 测试通过，覆盖原始发布文件、全部范围的准确汇总及加权比率；图表单元检查通过。
- 开发依赖安全检查当次报告 0 项已知漏洞；这不构成无漏洞保证。

## Lighthouse 13.8.0

采用与当前 Node 24.24.0 兼容的固定版本。13.8.0 已包含 GHSA-4693-2hjg-4r9x 的凭据报告修复及 GHSA-wc53-g59r-qjv2 的资源消耗修复。所有审计针对本地地址，不使用认证请求头或 LHCI 上传。

| 页面 | 配置 | Performance | Accessibility | Best Practices | SEO |
| --- | --- | --- | --- | --- | --- |
| Overview | mobile | 75 → 98 | 100 → 100 | 96 → 100 | 91 → 100 |
| Overview | desktop | 77 → 100 | 100 → 100 | 96 → 100 | 91 → 100 |
| Data Analysis | mobile | 100 → 96 | 95 → 100 | 96 → 100 | 90 → 100 |
| Data Analysis | desktop | 100 → 100 | 95 → 100 | 96 → 100 | 90 → 100 |

分数为修复前 → 修复后，均为单次本地模拟测量。性能受机器负载和模拟限速影响；Data Analysis 移动端 100 → 96 的变化不作为已证实的稳定性能退化，也未为追分继续改动。Overview 移动端 LCP 从 32.2s 降至约 2.5s，主要来自图片传输量的明确减少。

## 仅修复确认的问题

1. 筛选组误带 `aria-pressed`：将状态更新限定为实际按钮。
2. 主题按钮的朗读名称未包含可见文字：保持按钮外观，修正可访问名称。
3. 200% 文字放大造成指标溢出：指标网格随内容所需宽度换行，常规字号布局保持不变。
4. WebKit 触控未产生预期 SVG 点击：通过触控 pointerup 完成选择，保留鼠标和键盘逻辑。
5. WebKit 中关闭 Methodology 后焦点未稳定返回入口：显式恢复入口焦点。
6. ResizeObserver 循环提示：仅在宽度改变时于下一帧重绘，并在离开页面时取消待执行任务。
7. 两张原始照片合计 48,538,907 字节：新增同构图的响应式 WebP 副本。手机两份小图合计 79,666 字节，较大两图合计 193,588 字节。所有原图、来源和署名保留；原始研究材料未删除。
8. 补充缺失的页面描述；对浏览器默认 favicon 请求返回空响应，消除已确认的 404 控制台错误。

## 保留的限制

没有为了审计分数进行压缩打包、清理旧样式、更换图表框架或调整缓存架构。Lighthouse 仍提示未压缩/未使用样式、渲染阻塞、LCP 发现及缓存等改进空间，本轮未追分。桌面还有进一步缩小图片的建议，当前尺寸优先保留画质。

这些测试不代替实体手机、正式 Safari、VoiceOver/NVDA 或人工理解图表的测试。原生模态框可能把 Tab 焦点交给浏览器界面；测试禁止焦点进入背景网页控件，但不强行覆盖浏览器原生行为。跳转链接检查键盘激活，未更改 macOS/Safari 的系统 Tab 偏好。

本地 SEO 分数不代表公开收录；目前没有部署，哈希路由也未为搜索引擎重新设计。

## 复现与本地产物

运行方法见 [LOCAL_VERIFICATION.md](../docs/LOCAL_VERIFICATION.md)。

- [跨浏览器结果](browser/quality.json)
- [Chromium 全范围日志](browser/filters-chromium.log)、[Firefox](browser/filters-firefox.log)、[WebKit](browser/filters-webkit.log)
- [开发依赖审计](browser/dependency-audit.json)
- [Lighthouse 最终汇总](lighthouse/final/summary.json)
- 最终 HTML 报告：[Overview mobile](lighthouse/final/overview-mobile.html)、[Overview desktop](lighthouse/final/overview-desktop.html)、[Data Analysis mobile](lighthouse/final/data-mobile.html)、[Data Analysis desktop](lighthouse/final/data-desktop.html)
- 最终截图：[Overview desktop](browser/final-overview-1440.png)、[Data Analysis desktop](browser/final-data-1440.png)、[Overview mobile](browser/final-overview-390.png)、[Data Analysis mobile](browser/final-data-390.png)

JSON/HTML 报告、日志和截图仅保存在本地，被 Git 忽略。研究数据、清洗流程、SQL、Python 汇总和回归计算未改动。
