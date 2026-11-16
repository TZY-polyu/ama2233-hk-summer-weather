# 香港夏季高温与降雨分析

AMA2233 Data Analytics and Visualization 课程小组 project。

研究香港天文台站 **1991-2025 年每年 6-8 月**的高温与降雨，回答三个问题：长期趋势怎样、早期与近期的月份分布有什么差异、夏季温度与雨量有什么关联。

## 当前进度

[项目总体计划](项目总体计划.md)的四步均已完成：

| 阶段 | 状态 | 产出 |
| --- | --- | --- |
| 原始数据整理与完整性检查 | 完成 | 3 份原始 CSV、3,220 天逐日表、35 年完整性表 |
| 年度、月度与两时期指标 | 完成 | 35 个年度指标、105 个月度指标、两时期汇总 |
| 五张核心图 | 完成 | 图 1-5 的 300 dpi PNG 和 SVG，配色与统计口径统一 |
| 趋势、时期差异与温雨关联 | 完成 | 结果表、中文说明、逐年剔除和 Trace 敏感性检查 |

所有 35 个夏季均完整；早期 1991-2000 和近期 2016-2025 各包含 10 年。

推荐先看 [完整项目 Notebook](notebooks/03_complete_project.ipynb)、[中文结果说明](reports/结果说明.md)和[展示提纲](reports/展示提纲.md)。

## 主要发现

- 夏季均温每十年上升约 **0.317℃**，95% HAC 近似区间为 **0.224-0.411℃**。
- 近期比早期夏季均温高约 **0.76℃**，高温日平均每夏季增加 **24.2 天**。
- 夏季雨量线性趋势约 **-74.4 mm/十年**，区间跨过零，不能确定存在稳定的线性增减趋势。
- 夏季温雨原始相关系数为 **-0.623**，分别去掉年份趋势后为 **-0.701**；相关不代表因果。

这些结论只针对本站点和本项目时期。统计定义、区间和限制见结果说明。

## 从原始数据完整复现

需要 Python 3.13 和 [uv](https://docs.astral.sh/uv/)。在项目根目录运行：

```bash
uv sync --all-groups
uv run hk-weather complete
```

这会从 `data/raw/` 重建 `data/processed/`、`data/metrics/`、五张图及 `reports/` 下的结果表和中文结果说明。仅重建数据与指标时使用 `uv run hk-weather build`。

完整项目也可在 Jupyter 中打开 `notebooks/03_complete_project.ipynb`，选择项目 `.venv` 内核，Restart Kernel → Run All。命令行执行并保存输出：

```bash
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/03_complete_project.ipynb
```

各图独立 Notebook 的入口见 [notebooks/README.md](notebooks/README.md)。图 4 还保留从原始数据复算、核对现有月度表后导图的独立程序：

```bash
uv run python scripts/figure04_monthly_rainfall.py
```

## 检查

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run basedpyright
```

测试覆盖数据质量、指标定义、手算 HAC 方差、去趋势关联，以及从原始 CSV 生成五张图与结果表的命令行流程。

## 目录结构

| 目录 | 用途 |
| --- | --- |
| `data/raw/` | 保留原始内容的香港天文台 CSV |
| `data/processed/` | 清洗合并后的逐日表与完整性表 |
| `data/metrics/` | 年度、月度和时期汇总指标 |
| `notebooks/` | 分步、单图和完整项目 Notebook |
| `figures/` | 五张核心图的 PNG 和 SVG |
| `reports/` | 中文结果说明、数值表和展示提纲 |
| `src/` | 共用的数据处理、统计计算与绘图代码 |
| `tests/` | 单元与完整流程测试 |

## 一起修改

组员可以直接在GitHub网页上操作。尚未添加为协作者时，按以下步骤提交修改：

1. 登录自己的GitHub账号，打开[项目总体计划](项目总体计划.md)。
2. 点击文件右上角的铅笔按钮 **Edit this file**；如果出现 **Fork this repository**，点击它，在自己的账号下建立仓库副本。
3. 修改文字后，点击 **Preview** 检查格式。
4. 点击 **Commit changes…**／**Propose changes**，填写简短说明，例如“补充雨量数据处理方法”，并确认提交。
5. 按页面提示点击 **Create pull request**，填写标题并确认，把修改申请提交给原仓库。
6. 仓库管理员查看后点击 **Merge pull request**，修改才会进入大家共用的主仓库。

Pull Request（PR）就是“请把我的修改合并到原仓库”的申请。只在自己的Fork中保存，还不会更新原仓库。

如果已被添加为协作者，可以直接在原仓库编辑并提交；较大修改也可通过新分支和PR讨论。每次修改前先查看原仓库的最新版本，尽量避免多人同时改同一段。

修改范围、指标或图表时，请同步更新项目总体计划，并在提交说明中写清改动。操作参考[GitHub官方文件编辑说明](https://docs.github.com/en/repositories/working-with-files/managing-files/editing-files)。

## 公开数据

- [香港天文台每日气温数据](https://data.gov.hk/en-data/dataset/hk-hko-rss-daily-temperature-info-hko)
- [香港天文台每日总降雨量](https://data.gov.hk/en-data/dataset/hk-hko-rss-daily-total-rainfall)
