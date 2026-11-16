# 五张核心图

全部完成。数据为香港天文台站 1991-2025 年每年 6-8 月的 35 个完整夏季。
PNG 均为 2580 × 1920 像素、300 dpi；SVG 可缩放，字体转为路径。

| 图 | PNG | SVG | 内容 |
| --- | --- | --- | --- |
| 1 | [夏季均温趋势](01_summer_temperature_trend.png) | [矢量图](01_summer_temperature_trend.svg) | 年度均温、OLS 直线和每十年趋势的 HAC 区间 |
| 2 | [夏季雨量趋势](02_summer_rainfall_trend.png) | [矢量图](02_summer_rainfall_trend.svg) | 年度总雨量、OLS 直线和同口径区间 |
| 3 | [月均温比较](03_monthly_temperature_comparison.png) | [矢量图](03_monthly_temperature_comparison.svg) | 早期与近期各月均温的跨年平均 |
| 4 | [月雨量比较](04_monthly_rainfall_comparison.png) | [矢量图](04_monthly_rainfall_comparison.svg) | 每年各月总雨量的跨年平均 |
| 5 | [温雨关联](05_temperature_rainfall_scatter.png) | [矢量图](05_temperature_rainfall_scatter.svg) | 同年配对散点和带截距 OLS 线 |

图 3、4 比较 1991-2000 与 2016-2025，各 10 个完整夏季。早期统一为蓝色
`#246C8A`，近期为橙色 `#C05A37`。月雨量不是十年累计量。

图 1、2 的区间为 Newey-West HAC 约 95% 区间：3 年滞后、Bartlett 权重、
n/(n-2) 修正和正态近似，数字与 `reports/trend_results.csv` 一致。
图 5 的线展示未经去趋势的关联；去趋势相关和逐年剔除结果另见结果表，相关不代表因果。

在项目根目录运行 `uv run hk-weather complete` 可重建所有图和结果。
[各图 Notebook](../notebooks/README.md)与[完整项目 Notebook](../notebooks/03_complete_project.ipynb)
提供运行代码、指标表和图像预览。[中文结果说明](../reports/结果说明.md)解释实际结果。
