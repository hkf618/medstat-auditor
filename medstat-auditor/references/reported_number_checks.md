# 数值复核指引

先核对 PDF 中的页码、表格行列或正文段落。按原样抄录数字，保留末尾的零、不等号、组别和时间点。以下例子使用虚构数值。命令在技能目录下运行，使用可用的 Python 3.8 或更高版本，无需额外软件包。

在 Windows 版 WorkBuddy 中，可以用 PowerShell 的 `& "$env:USERPROFILE\.workbuddy\binaries\python\envs\default\Scripts\python.exe"` 替换下文的 `python`，调用 WorkBuddy 自带的环境。

## 人数与百分比

适用于同一分析人群中按整数计数直接计算的百分比。先确认该行的有效分母，例如某结局仅在完成随访者中测量。调查加权比例、调整后预测概率、发生密度和 Kaplan–Meier 估计需按各自的方法审查。仅给出“大约”“小于”或范围时保留作者的限定语，跳过精确值检查。

例如，表中报告 7/30（23.3%）。输入报告值和已知人数：

```text
python scripts/check_reported.py percent 23.3 30 --count 7 --source "Table 1, follow-up"
```

原文只给分母和百分比时，省略 `--count`。工具会返回在报告精度下可能的最小和最大人数。例如，分母 30 时，18.0% 对应的范围内没有整数人数。仅凭百分比推得的候选人数不能写成作者报告的观察值。百分比核查借鉴 scrutiny 的 GRIM 方法。[scrutiny 方法说明](https://cran.r-project.org/web/packages/scrutiny/vignettes/grim.html)

## 诊断研究的四格表

先确认同一分析集、阳性定义、参考标准、阈值、时间点和分析单位。患者、病灶、图像以及不同阅片者的结果要分开。按原文的行列标题定位四格，即使原表转置也要按含义输入。下表是虚构示例。

| 待评价检测 | 参考标准阳性 | 参考标准阴性 |
| --- | ---: | ---: |
| 阳性 | 真阳性 TP = 36 | 假阳性 FP = 9 |
| 阴性 | 假阴性 FN = 4 | 真阴性 TN = 51 |

| 原文报告项 | 复算分数 | 示例结果 |
| --- | --- | ---: |
| 灵敏度 `--sensitivity` | TP / (TP + FN) = 36/40 | 90.0% |
| 特异度 `--specificity` | TN / (TN + FP) = 51/60 | 85.0% |
| 阳性预测值 `--ppv` | TP / (TP + FP) = 36/45 | 80.0% |
| 阴性预测值 `--npv` | TN / (TN + FN) = 51/55 | 92.7% |
| 总体准确率 `--accuracy` | (TP + TN) / 四格合计 = 87/100 | 87.0% |

只输入原文实际报告的项目，至少一项。百分数选 `percent` 并去掉百分号，0 至 1 的比例选 `proportion`。保留末位零。不同单位分开运行。若原表列出四格对应的有效总数，用 `--total` 一并核对。若总数不符，先查缺失、无法判读或未完成参考检查的记录，不能自动删去或归入阴性。

```text
python scripts/check_reported.py diagnostic --tp 36 --fp 9 --fn 4 --tn 51 --total 100 --unit percent --sensitivity 90.0 --specificity 85.0 --ppv 80.0 --npv 92.7 --accuracy 87.0 --source "Table A"
python scripts/check_reported.py diagnostic --tp 36 --fp 9 --fn 4 --tn 51 --unit proportion --sensitivity 0.80 --ppv 0.90 --source "Table B"
```

第一例五项相容。第二例的灵敏度与阳性预测值均不相容，可提示核查列名和分母。仅凭这两个数字无法确定作者是否调换了列。记录 `metrics` 下各项原值、分子、分母、近似复算值和状态。脚本用精确分数比较，刚好相差半个末位单位时标记为舍入边界。若没有检测阳性者，阳性预测值的分母为零，结果为 `not_assessable`，不能记为 0%。

仅适用于同一张未加权四格表直接得到的样本内比率。排除外部患病率校正的预测值、平衡准确率、跨折或跨阅片者平均值，以及其他调整后的估计。不能将样本内预测值直接外推到其他人群。缺少可靠参考标准时，按原文核查阳性或阴性符合率及其方向。不要把方法间的一致性解释为诊断效能。

计算方法参考 [epiR 的诊断试验示例](https://cran.r-project.org/web/packages/epiR/vignettes/epiR_diagnostic_tests.html) 和 [caret 对参考类别与患病率的处理](https://search.r-project.org/CRAN/refmans/caret/help/confusionMatrix.html)。参考标准与一般比较方法的区别见 [FDA 诊断试验报告指引](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/statistical-guidance-reporting-results-studies-evaluating-diagnostic-tests-guidance-industry-and-fda)。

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

## 点估计与双侧 Wald 置信区间

先复核原表、表注和方法部分，确保点估计和区间对应同一结局、组别方向、时间点、模型和调整集。记录置信水平以及说明区间算法和计算尺度的原文位置。只有确定使用双侧、对称构造的 Wald 区间时才运行 `wald-ci`。仅凭“95% CI”或“OR”无法确定算法。

| 已确认的报告方式 | 参数 | 核对关系 |
| --- | --- | --- |
| 在报告尺度上直接构造的对称区间，例如均数差、回归系数 | `--scale linear` | 点估计应接近上下限的算术平均值 |
| 在对数尺度上构造区间，取指数后报告 OR、RR 或 HR | `--scale log` | 输入三个正的比值，点估计的平方应接近上下限的乘积 |

若表中已经报告对数系数和相应的对数尺度上下限，应按该表中直接对称的数值用 `linear`，不能再取一次对数。跳过单侧区间、轮廓似然区间、精确区间、百分位 Bootstrap 区间、经过截断的区间和贝叶斯可信区间。上下限倒置或相同、比值显示为零或方法不清时，先核实原表与未舍入输出，标为待核验。

下列虚构示例依次传入点估计、下限和上限。

```text
python scripts/check_reported.py wald-ci 1.20 0.80 1.80 --scale log --source "Table 3, OR"
python scripts/check_reported.py wald-ci 1.21 0.80 1.80 --scale log --source "Table 4, RR"
python scripts/check_reported.py wald-ci 1.30 0.80 1.80 --scale log --source "Table 5, HR"
python scripts/check_reported.py wald-ci -0.50 -1.40 0.40 --scale linear --source "Table 6, mean difference"
```

前三例的区间均为 0.80 到 1.80，几何中心为 1.20。第一例相容。考虑端点末位舍入后，可能的中心约为 1.19458 至 1.20541，所以第二例报告的 1.21 有可能由舍入产生。第三例报告的 1.30 虽然在区间内，按所述对数尺度仍无法复现。第四例在原尺度上相容。

脚本分别保留三个数的报告精度。若用印出的上下限计算所得中心严格落在点估计的舍入范围内，返回 `compatible`。若只有考虑端点舍入或恰好落在边界才可能吻合，返回 `rounding_dependent`。若所有允许的中心均与点估计的舍入范围分离，返回 `inconsistent`。用分数精确比较，输出的 `implied_center_approx` 和 `possible_center_range_approx` 是便于阅读的近似值。

只核对中心关系，无法据此验证区间宽度、标准误、置信水平或 P 值。遇到不一致，回查模型、尺度、脚注与原始输出，保留作者的原值。涉及分析方法选择或论文结论的判断需人工复核。

方法参考 [metafor 的 conv.wald](https://wviechtb.github.io/metafor/reference/conv.wald.html) 对变换尺度和舍入误差的处理，以及 [Cochrane 手册第 6 章](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-06) 对差值与比值的区分。

## 写入审查报告

| 工具结果 | 报告用语 |
| --- | --- |
| `compatible` | “与所述分母或方法相容。”记录原文值、复算值或候选范围。 |
| `rounding_dependent` | “受报告精度或舍入约定影响。”保留范围，必要时请作者提供未舍入结果。 |
| `not_assessable` | “该项分母为零，无法按本表计算，待核验。”保留其余项目的复核结果。 |
| `inconsistent` | “按所述分母或检验方法无法复现。”复查原表、缺失值、检验方向和校正方法后再列入问题清单。 |

每项记录附上原文定位。能否改变主要结论需结合预设阈值和研究设计另行判断。脚本无法执行时可按上述原则手算并记录步骤，未复算的条目标为“待核验”。
