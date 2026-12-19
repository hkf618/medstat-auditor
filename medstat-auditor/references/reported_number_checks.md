# 人数百分比、整数观测值的均值与 Z 检验复核

先核对 PDF 中的页码、表格行列或正文段落。按原样抄录数字，保留末尾的零、不等号、组别和时间点。以下例子使用虚构数值。命令在技能目录下运行，使用可用的 Python 3.8 或更高版本，无需额外软件包。

在 Windows 版 WorkBuddy 中，可以用 PowerShell 的 `& "$env:USERPROFILE\.workbuddy\binaries\python\envs\default\Scripts\python.exe"` 替换下文的 `python`，调用 WorkBuddy 自带的环境。

## 人数与百分比

适用于同一分析人群中按整数计数直接计算的百分比。先确认该行的有效分母，例如某结局仅在完成随访者中测量。调查加权比例、调整后预测概率、发生密度和 Kaplan–Meier 估计需按各自的方法审查。仅给出“大约”“小于”或范围时保留作者的限定语，跳过精确值检查。

例如，表中报告 7/30（23.3%）。输入报告值和已知人数：

```text
python scripts/check_reported.py percent 23.3 30 --count 7 --source "Table 1, follow-up"
```

原文只给分母和百分比时，省略 `--count`。工具会返回在报告精度下可能的最小和最大人数。例如，分母 30 时，18.0% 对应的范围内没有整数人数。仅凭百分比推得的候选人数不能写成作者报告的观察值。百分比核查借鉴 scrutiny 的 GRIM 方法。[scrutiny 方法说明](https://cran.r-project.org/web/packages/scrutiny/vignettes/grim.html)

## 整数观测值的均值

先确认该组、该时间点每个分析单位贡献一个整数，例如一次单项评分或一个计数。用该项剔除缺失值后的实际观测数 `n`，核对其未加权算术均值。不要拿总入组人数替代有效人数。连续测量、多个条目的平均分、插补值、加权或调整后的均值不适用。若只知道表格把个体值显示成整数，仍需确认原始计分规则。

```text
python scripts/check_reported.py integer-mean 2.29 7 --source "Table 2, item A"
python scripts/check_reported.py integer-mean 2.30 7 --source "Table 2, item B"
```

按 [scrutiny 的 GRIM 方法](https://cran.r-project.org/web/packages/scrutiny/vignettes/grim.html)，把报告均值上下各扩展半个末位单位，乘以有效观测数，检查区间内能否容纳整数总和。`possible_sum_range` 给出最小和最大候选总和。第一例中 16 ÷ 7 约为 2.2857，保留两位小数得到 2.29。第二例的区间为 [16.065, 16.135]，其中没有整数。若原文只写 2.3，候选总和 16 就符合要求。不能自行补零或删零。

若只有端点符合，记录 `rounding_dependent`。例如 1 ÷ 8 = 0.125，报告为 0.12 或 0.13 都要核对舍入约定。若 `can_exclude_means` 为 `false`，在该样本量和精度下，允许两种边界舍入时任何末位组合都能通过。此时注明“该检查无法区分”，另查计分上下限、允许分值及缺失处理。

这项检查只核对总和能否为整数。候选总和不能作为观察数据写回报告。出现不一致时，优先复核分母、计分规则、转录与舍入方式，不据此推断研究不当或更改论文结论。

## Z 统计量与 P 值

适用于检验统计量按标准正态分布换算的原始 P 值。确认同一行、同一模型、同一次比较及检验方向。双侧选 `two`，右尾选 `upper`，左尾选 `lower`。保留 Z 的正负号。原文方向含糊、仅给显著性星号、采用多重校正、置换检验或精确检验时，记录所缺资料。t、F、χ² 等统计量需使用对应分布和自由度另行复核。

```text
python scripts/check_reported.py z 1.96 .05 --relation lt --tail two --source "p. 4, primary outcome"
```

`eq/lt/le/gt/ge` 分别对应 =、<、≤、>、≥。工具将打印的 Z 值扩展半个末位单位，按检验方向复算 P 值范围。等号右侧也按报告精度处理，不等号右侧保留原阈值。示例中 P 值范围跨越 0.05，应核对未舍入的 Z 值。输出为近似浮点数，极端单侧尾部可能显示为 1。报告中出现 P = .000 时，即便舍入后数值相容，仍应单独标记表述问题，并依据原始输出核对可报告的上限。此处采用 statcheck 对报告精度和检验方向的处理思路。[statcheck 项目说明](https://cran.rstudio.com/web/packages/statcheck/readme/README.html)

若原文为 P < 2.2 × 10⁻¹⁶，可直接输入原文中的数值。含空格时用引号将整个数值括起。

```text
python scripts/check_reported.py z 8.50 "2.2 × 10⁻¹⁶" --relation lt --tail two
python scripts/check_reported.py z 8.00 2.2e-16 --relation lt --tail two
```

这两个虚构例子采用相同的双侧阈值。Z = 8.50 时相容，Z = 8.00 时不相容。保留原文不等号和尾数精度，`2.70 × 10⁻³` 也可写成 `2.70×10^-3` 或 `2.70e-3`。若 PDF 复制后只剩 `2.2×10-16` 或 `2.2×1016`，回看原页确认上标和负号，不猜测指数。[statcheck 的文本提取局限](https://statcheck.io/)和 [R 的 P 值输出说明](https://stat.ethz.ch/R-manual/R-devel/library/base/html/format.pval.html)可供参考。

## 写入审查报告

| 工具结果 | 报告用语 |
| --- | --- |
| `compatible` | “与所述分母或方法相容。”记录原文值、复算值或候选范围。 |
| `rounding_dependent` | “受报告精度或舍入约定影响。”保留范围，必要时请作者提供未舍入结果。 |
| `inconsistent` | “按所述分母或检验方法无法复现。”复查原表、缺失值、检验方向和校正方法后再列入问题清单。 |

每项记录附上原文定位。能否改变主要结论需结合预设阈值和研究设计另行判断。脚本无法执行时可按上述原则手算并记录步骤，未复算的条目标为“待核验”。
