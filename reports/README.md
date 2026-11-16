# 课程 project 结果

先看 [中文结果说明](结果说明.md)，其中包含五张图、实际计算结果、统计定义和限制。
[展示提纲](展示提纲.md)可用于课堂讲解或录制项目介绍。

运行 `uv run hk-weather complete` 从原始数据生成：

| 文件 | 内容 |
| --- | --- |
| `trend_results.csv` | 四个年度指标的 OLS 趋势和 95% HAC 近似区间，含每十年单位 |
| `trend_lag_sensitivity.csv` | HAC 滞后 1、3、5 年的比较 |
| `annual_period_differences.csv` | 两时期年度均值、样本数和近期减早期的差值 |
| `monthly_period_differences.csv` | 月均温、月总雨量的两时期差异 |
| `temperature_rainfall_correlations.csv` | 原始和分别去除年份趋势后的 Pearson r |
| `leave_one_year_out.csv` | 逐次剔除一个年份，并重新去趋势的 35 次结果 |
| `trace_sensitivity.csv` | Trace 统一按 0、0.025、0.05 mm 的复算结果 |
| `figure04_values.csv` | 图 4 六个柱值、实际年份及 Trace 误差上界 |
| `结果说明.md` | 由结果表生成的中文说明与图像链接 |

趋势区间按年度相关性修正，使用渐近正态近似。时期差值属于描述性比较；逐年剔除范围
不是置信区间；Trace 的 0.05 mm 情景是保守边界。具体计算见
[统计模块](../src/hk_summer_weather/statistics.py)与[完整 Notebook](../notebooks/03_complete_project.ipynb)。

[图 4 使用说明](figure04_使用说明.md)保留单图核查和运行入口。
