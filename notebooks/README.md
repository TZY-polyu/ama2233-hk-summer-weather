# 项目 Notebook

先在项目根目录运行 `uv sync --all-groups`，然后在 Jupyter 或 VS Code 中选择项目
`.venv` 的 Python 内核。每份 Notebook 均可 Restart Kernel → Run All。

推荐从 [03_complete_project.ipynb](03_complete_project.ipynb) 开始：从三份原始日 CSV
重建全部数据、五张图、统计结果表和中文结果说明，并逐步展示结果。

| 文件 | 用途 |
| --- | --- |
| [01_data_preparation_and_metrics.ipynb](01_data_preparation_and_metrics.ipynb) | 数据整理、完整性检查、年度/月度/时期指标 |
| [02_figure01_summer_temperature.ipynb](02_figure01_summer_temperature.ipynb) | 图 1 夏季均温趋势 |
| [02_figure02_summer_rainfall.ipynb](02_figure02_summer_rainfall.ipynb) | 图 2 夏季总雨量趋势 |
| [02_figure03_monthly_temperature.ipynb](02_figure03_monthly_temperature.ipynb) | 图 3 两时期月均温比较 |
| [02_figure04_monthly_rainfall.ipynb](02_figure04_monthly_rainfall.ipynb) | 图 4 两时期月雨量比较 |
| [02_figure05_temperature_rainfall.ipynb](02_figure05_temperature_rainfall.ipynb) | 图 5 温雨散点与拟合线 |
| [03_complete_project.ipynb](03_complete_project.ipynb) | 完整课程 project，含稳健性核查 |

单图 Notebook 也会先由原始数据重建指标。图 1、2 共用年度趋势函数，运行其中一份会
同时更新两张年度图；图 3、4 同理。图 5 独立导出。绘图实现集中在 `src/` 中，
避免多份 Notebook 的计算或样式出现偏差。当前代码使用 Polars、NumPy 和 Matplotlib，
无需另装 pandas 或 SciPy。

命令行保存运行输出：

```bash
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/03_complete_project.ipynb
```
