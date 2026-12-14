# 百分比与 Z 检验复核

先核对 PDF 中的页码、表格行列或正文段落。按原样抄录数字，保留末尾的零、不等号、组别和时间点。以下例子使用虚构数值。命令在技能目录下运行，使用可用的 Python 3.8 或更高版本，无需额外软件包。

在 Windows 版 WorkBuddy 中，可以用 PowerShell 的 `& "$env:USERPROFILE\.workbuddy\binaries\python\envs\default\Scripts\python.exe"` 替换下文的 `python`，调用 WorkBuddy 自带的环境。

## 人数与百分比

适用于同一分析人群中按整数计数直接计算的百分比。先确认该行的有效分母，例如某结局仅在完成随访者中测量。调查加权比例、调整后预测概率、发生密度和 Kaplan–Meier 估计需按各自的方法审查。仅给出“大约”“小于”或范围时保留作者的限定语，跳过精确值检查。

例如，表中报告 7/30（23.3%）。输入报告值和已知人数：

```text
python scripts/check_reported.py percent 23.3 30 --count 7 --source "Table 1, follow-up"
```

原文只给分母和百分比时，省略 `--count`。工具会返回在报告精度下可能的最小和最大人数。例如，分母 30 时，18.0% 对应的范围内没有整数人数。仅凭百分比推得的候选人数不能写成作者报告的观察值。百分比核查借鉴 scrutiny 的 GRIM 方法。[scrutiny 方法说明](https://cran.r-project.org/web/packages/scrutiny/vignettes/grim.html)

## Z 统计量与 P 值

适用于检验统计量按标准正态分布换算的原始 P 值。确认同一行、同一模型、同一次比较及检验方向。双侧选 `two`，右尾选 `upper`，左尾选 `lower`。保留 Z 的正负号。原文方向含糊、仅给显著性星号、采用多重校正、置换检验或精确检验时，记录所缺资料。t、F、χ² 等统计量需使用对应分布和自由度另行复核。

```text
python scripts/check_reported.py z 1.96 .05 --relation lt --tail two --source "p. 4, primary outcome"
```

`eq/lt/le/gt/ge` 分别对应 =、<、≤、>、≥。工具将打印的 Z 值扩展半个末位单位，按检验方向复算 P 值范围。等号右侧也按报告精度处理，不等号右侧保留原阈值。示例中 P 值范围跨越 0.05，应核对未舍入的 Z 值。输出为近似浮点数，极端单侧尾部可能显示为 1。报告中出现 P = .000 时，即便舍入后数值相容，仍应单独标记表述问题，并依据原始输出核对可报告的上限。此处采用 statcheck 对报告精度和检验方向的处理思路。[statcheck 项目说明](https://cran.rstudio.com/web/packages/statcheck/readme/README.html)

若原文为 P < 2.2 × 10⁻¹⁶，可输入 `python scripts/check_reported.py z 8.50 2.2e-16 --relation lt --tail two`（虚构双侧 Z 检验示例）。保留原文不等号；它给出 P 值上限。等号后的科学计数法保留尾随零，例如 `2.70e-3`。此格式也适用于 R 输出的小 P 值阈值。[R 的 P 值输出说明](https://stat.ethz.ch/R-manual/R-devel/library/base/html/format.pval.html)

## 写入审查报告

| 工具结果 | 报告用语 |
| --- | --- |
| `compatible` | “与所述分母或方法相容。”记录原文值、复算值或候选范围。 |
| `rounding_dependent` | “受报告精度或舍入约定影响。”保留范围，必要时请作者提供未舍入结果。 |
| `inconsistent` | “按所述分母或检验方法无法复现。”复查原表、缺失值、检验方向和校正方法后再列入问题清单。 |

每项记录附上原文定位。能否改变主要结论需结合预设阈值和研究设计另行判断。脚本无法执行时可按上述原则手算并记录步骤，未复算的条目标为“待核验”。
