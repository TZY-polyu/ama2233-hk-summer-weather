# 指标数据

`uv run hk-weather build` 或 `uv run hk-weather complete` 从原始日 CSV 生成：

| 文件 | 内容 | 本次行数 |
| --- | --- | ---: |
| `annual_summer_metrics.csv` | 每年夏季均温、总雨量、高温日、雨日 | 35 |
| `monthly_summer_metrics.csv` | 每年 6、7、8 月的月均温和月总雨量 | 105 |
| `period_annual_summary.csv` | 两时期年度指标的跨年平均 | 2 |
| `period_monthly_summary.csv` | 两时期各月指标的跨年平均 | 6 |

研究年份为 1991-2025；早期 1991-2000 与近期 2016-2025 各 10 年。
仅使用三类日观测都完整的 92 天夏季。夏季均温按日等权；月雨量先逐年逐月求和，
再在时期内跨年平均。第四步的趋势、差值和相关结果见 [reports](../../reports/README.md)。
