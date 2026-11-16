# 图 4 使用说明

图已完成：[PNG](../figures/04_monthly_rainfall_comparison.png)为 300 dpi、2580 × 1920；
[SVG](../figures/04_monthly_rainfall_comparison.svg)可缩放，字体转为路径。

比较香港天文台站 1991-2000 与 2016-2025 每年 6-8 月，两时期各 10 个完整夏季。
先求每年每月总雨量，再跨年平均。柱高不是十年累计量，也不是日均雨量。

| 月份 | 早期（mm） | 近期（mm） | 近期减早期（mm） |
| --- | ---: | ---: | ---: |
| 6 月 | 456.66 | 427.52 | -29.14 |
| 7 月 | 443.26 | 331.43 | -111.83 |
| 8 月 | 514.59 | 498.84 | -15.75 |

两个时期均以 8 月平均月雨量最高。近期三个夏季月份的均值均低于早期，7 月差值最大。
这是描述性比较，不能仅凭柱状图推断长期趋势或原因。

Trace 雨量按 0 mm 近似，每根柱的保守误差上界为 0.125-0.285 mm，不能改变上述比较方向。
完整数值、实际年份和上界见 [figure04_values.csv](figure04_values.csv)。
图 3、4 共用早期蓝色 `#246C8A`、近期橙色 `#C05A37`。

## 运行

统一使用项目的 Python 3.13 环境。在项目根目录运行：

```bash
uv sync --all-groups
uv run python scripts/figure04_monthly_rainfall.py
```

程序先在临时目录从三份原始 CSV 复算，核对现有 105 个月度指标和 6 个时期均值，
再核对 `figure04_values.csv` 中的柱值并重新导出图 4。
原始数据中的缺失不补零，质量标记必须为 C，三类观测均完整的夏季才入选。

也可打开 [图 4 Notebook](../notebooks/02_figure04_monthly_rainfall.ipynb)，选择项目 `.venv`
内核，Restart Kernel → Run All。该 Notebook 调用共用月度绘图函数，同时导出图 3、4。
要重建整个 project（包含本数值表）请运行 `uv run hk-weather complete`。
