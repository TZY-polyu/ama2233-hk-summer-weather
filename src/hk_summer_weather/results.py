"""Export numerical results and a concise Chinese course-project explanation."""

import csv
from io import StringIO
from pathlib import Path
from typing import Final

import numpy as np
import polars as pl

from hk_summer_weather.analysis import AnalysisTables, float_values

METRIC_LABELS: Final = {
    "summer_mean_temp_c": "夏季均温（℃）",
    "summer_total_rainfall_mm": "夏季总雨量（mm）",
    "hot_days_ge_33c": "高温日（天）",
    "rainy_days_ge_0_1mm": "雨日（天）",
    "monthly_mean_temp_c": "月均温（℃）",
    "monthly_total_rainfall_mm": "月总雨量（mm）",
}
HEADER_LABELS: Final = {
    "metric": "指标",
    "n": "有效年数",
    "month": "月份",
    "change_per_decade": "每十年变化",
    "ci_low_per_decade": "95%区间下限",
    "ci_high_per_decade": "95%区间上限",
    "early_n": "早期年数",
    "recent_n": "近期年数",
    "early_mean": "早期均值",
    "recent_mean": "近期均值",
    "difference": "近期减早期",
    "trace_mm_assumed": "Trace赋值（mm）",
    "maximum_added_summer_rainfall_mm": "单年最多追加（mm）",
    "mean_added_summer_rainfall_mm": "年均追加（mm）",
    "rainfall_change_per_decade": "雨量每十年变化（mm）",
    "raw_r": "原始r",
    "detrended_r": "去趋势r",
}


def markdown_table(frame: pl.DataFrame) -> str:
    """Format a small result table for GitHub without an extra dependency."""
    rounded = frame.with_columns(pl.col(pl.Float64).round(3))
    if "metric" in rounded.columns:
        rounded = rounded.with_columns(pl.col("metric").replace_strict(METRIC_LABELS))
    rounded = rounded.rename(
        {name: HEADER_LABELS.get(name, name) for name in rounded.columns}
    )
    with StringIO(rounded.write_csv()) as buffer:
        data = list(csv.reader(buffer))
    rows = [data[0], ["---"] * rounded.width, *data[1:]]
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)


def write_results(tables: AnalysisTables, output: Path) -> None:
    """Save the fourth-step tables and explain their definitions and limits."""
    output.mkdir(parents=True, exist_ok=True)
    for stem, frame in (
        ("trend_results", tables.trends),
        ("trend_lag_sensitivity", tables.lag_sensitivity),
        ("annual_period_differences", tables.annual_differences),
        ("monthly_period_differences", tables.monthly_differences),
        ("temperature_rainfall_correlations", tables.correlations),
        ("leave_one_year_out", tables.leave_one_out),
        ("trace_sensitivity", tables.trace_sensitivity),
        ("figure04_values", tables.figure04_values),
    ):
        frame.write_csv(output / f"{stem}.csv")
    trends = tables.trends.select(
        "metric",
        "n",
        "change_per_decade",
        "ci_low_per_decade",
        "ci_high_per_decade",
    )
    raw_r = float(np.mean(float_values(tables.correlations, "raw_r")))
    adjusted_r = float(np.mean(float_values(tables.correlations, "detrended_r")))
    loo = tables.leave_one_out
    raw_min, raw_max = (
        float(float_values(loo, "raw_r").min()),
        float(float_values(loo, "raw_r").max()),
    )
    adjusted_min, adjusted_max = (
        float(float_values(loo, "detrended_r").min()),
        float(float_values(loo, "detrended_r").max()),
    )
    text = f"""# 香港夏季高温与降雨：课程 project 结果说明

## 项目做了什么

使用香港天文台站 1991-2025 年每年 6-8 月的日均温、日最高温和日雨量，
回答三个问题：夏季是否越来越热、雨量如何变化，以及温度与雨量是否有关联。
三份观测均完整的年份才进入分析。本次共有 **35 个完整夏季、3,220 天、105 个月**；
早期 1991-2000 和近期 2016-2025 各包含 10 个完整夏季。

## 1. 长期变化（图 1、2）

{markdown_table(trends)}

`change_per_decade` 是每十年变化；两个 `ci` 列是约 95% 区间的下限和上限。
均温单位为 ℃，雨量单位为 mm，高温日与雨日单位为天。
35 年的夏季均温和高温日数呈上升趋势。
雨量和雨日趋势的区间覆盖零，现有数据不能确定它们存在稳定的线性增减趋势。

![图1 夏季平均气温趋势](../figures/01_summer_temperature_trend.png)

![图2 夏季总降雨量趋势](../figures/02_summer_rainfall_trend.png)

每个年度指标对年份做带截距的 OLS 线性拟合。区间使用 Newey-West HAC，
主设定滞后 3 年、Bartlett 权重和 n/(n-2) 修正，正态近似临界值 1.96。
这考虑短期年度相关性；样本只有 35 年，区间仍是近似结果。
`trend_lag_sensitivity.csv` 同时列出滞后 1、3、5 年的结果供核查。

## 2. 早期与近期比较（图 3、4）

{markdown_table(tables.annual_differences)}

差值为“近期均值减早期均值”。近期夏季均温高约 0.76℃，
高温日平均每个夏季多 24.2 天；总雨量平均少 156.72 mm，雨日多 3.9 天。
这些是两个十年样本的描述性差异，不能单独用作长期趋势显著性的证据。

{markdown_table(tables.monthly_differences)}

三个夏季月份近期都较早期温暖，7 月均温差最大，约 1.00℃。
近期三个夏季月份的平均月总雨量都较低，7 月降幅最大，为 111.83 mm。
两个时期都是 8 月平均月总雨量最高。
月雨量先逐年逐月求和，再在时期内跨年平均；不是十年累计量。

![图3 各月平均气温比较](../figures/03_monthly_temperature_comparison.png)

![图4 各月平均月总雨量比较](../figures/04_monthly_rainfall_comparison.png)

## 3. 温度与雨量的关联（图 5）

同一年配对的 Pearson 相关系数为 **r = {raw_r:.3f}**；
两列分别去掉线性年份趋势后，相关系数为 **r = {adjusted_r:.3f}**。
在本样本内，雨量较多的夏季通常较凉；相关不代表因果。
图 5 的拟合线展示原始关联，去趋势结果另列在结果表中。

![图5 夏季温度与雨量关联](../figures/05_temperature_rainfall_scatter.png)

逐次剔除一个年份，并对剩余年份重新去趋势：原始 r 的范围为
[{raw_min:.3f}, {raw_max:.3f}]，去趋势 r 的范围为
[{adjusted_min:.3f}, {adjusted_max:.3f}]。
详细 35 次结果见 `leave_one_year_out.csv`，用于判断单一年份的影响，
没有把逐年剔除范围当作置信区间。

## 4. Trace 雨量近似是否影响结果

{markdown_table(tables.trace_sensitivity)}

Trace 表示小于 0.05 mm 的微量降雨，主分析按 0 mm 近似，保留原始标记。
另把所有 Trace 统一设为 0.025 mm 和 0.05 mm 复算。
0.05 mm 是保守边界情景，不是实际测得雨量；这些情景中趋势与相关结果变化很小。
各年追加雨量的保守上界等于该年 Trace 天数乘 0.05 mm。
三个情景没有穷举所有可能的逐日微量雨量分配。

## 指标、限制与复现

- 高温日：日最高温 ≥33℃；雨日：日雨量 ≥0.1 mm。Trace 不计入雨日。
- 夏季均温对 92 个日均温直接取平均，不把不同长度月份等权平均。
- 数据质量仅接受原始 C 标记；缺失不补零，日期重复直接报错。
- 单一站点和 35 年样本不能代表香港所有地区，也不能据此归因气候变化机制。
- 没有把雨量与温度的相关关系解释为降雨造成降温的因果结论。
- 运行 `uv run hk-weather complete` 可从原始 CSV 重建所有数据、五张图和本说明。
- 完整过程与图像预览见 `notebooks/03_complete_project.ipynb`。

## 数据和方法来源

- [香港天文台日气温数据](https://data.gov.hk/en-data/dataset/hk-hko-rss-daily-temperature-info-hko)
- [香港天文台日总雨量](https://data.gov.hk/en-data/dataset/hk-hko-rss-daily-total-rainfall)
- [天文台 Trace 定义](https://www.hko.gov.hk/en/cis/dailyExtract.htm)
- [Newey-West HAC 方法说明](https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_hac.html)

本项目用 NumPy 实现带截距的 OLS 与 HAC；无需安装 statsmodels。
数据快照下载于 2026-11-06，分析范围固定为 1991-2025 年夏季。
"""
    _ = (output / "结果说明.md").write_text(text, encoding="utf-8")
