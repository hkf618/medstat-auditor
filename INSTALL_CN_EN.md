# WorkBuddy 安装指南 / Installation Guide

## 目标平台
本包适用于 WorkBuddy。技能目录包含 `SKILL.md`、审查规则、报告模板和数值复核脚本。数值复核脚本使用 Python 3.8 或更高版本的标准库。

## 方式一：WorkBuddy 技能市场/开放平台上传 ZIP
1. 打开 WorkBuddy。
2. 进入左侧“专家·技能·连接器”→“技能”→“技能市场”。
3. 如具备创建权限，点击“添加技能”→“创建技能”或使用开放平台的上传入口。
4. 上传本压缩包 `MedStat_Auditor_WorkBuddy_2_5_0.zip`。
5. 检查展示名称、简介、版本及示例；确认解析成功后安装/启用。
6. 在对话中要求“使用 MedStat Auditor 审查这篇医学论文”。

## 方式二：本地导入
若你的 WorkBuddy 版本提供“导入技能”：
1. 解压 ZIP，得到 `medstat-auditor/` 目录。
2. 确认该目录第一层直接包含 `SKILL.md`、`references/`、`scripts/` 和 `templates/`。
3. 在 WorkBuddy 的技能管理界面选择导入，选择该目录或将其重新压缩为 ZIP 后导入。
4. 安装后重启/刷新（若客户端提示需要）。
5. 在技能管理界面确认 MedStat Auditor 已启用。

## 结构核对
medstat-auditor/
- SKILL.md（必需，含WorkBuddy所需YAML字段）
- references/（按需读取的规则）
- scripts/（人数百分比、诊断研究四格表、整数观测值的均值、Z 检验和双侧 Wald 区间中心复核）
- templates/（Word/Excel模板）

## 首次测试指令
“请使用 MedStat Auditor 审查我上传的论文。先核验文献身份和PDF完整性，再进行统计学与医学专业方法审查。每项问题必须给出PDF页码、表格/图号、严重程度、置信度和修改建议。不要编造数据或声称完成未执行的原始数据分析。”

## 注意
WorkBuddy 不同版本的导入入口可能不同。可在新对话中输入“请核对表 1 的 7/30（23.3%）”，确认能返回相容结果；输入“请核对表 1 的 7/30（18.0%）”，应提示复核原表和分母。

也可输入“请用 MedStat Auditor 核对这张虚构的诊断四格表。按同一参考标准和阈值，100 人中真阳性 36、假阳性 9、假阴性 4、真阴性 51，报告灵敏度 90.0%、阳性预测值 80.0%。”应分别得到 36/40 和 36/45，两项相容。

## English

Import the `medstat-auditor` directory into WorkBuddy. Keep its rules, scripts and templates together. The numeric checks use Python 3.8+ with the standard library. From the skill directory run `python scripts/check_reported.py percent 23.3 30 --count 7` to verify the checker. The expected status is `compatible`.

For an unweighted diagnostic table with a confirmed reference standard, try `python scripts/check_reported.py diagnostic --tp 36 --fp 9 --fn 4 --tn 51 --total 100 --unit percent --sensitivity 90.0 --ppv 80.0`. The two results should be compatible with 36/40 and 36/45, respectively.

Use `python scripts/check_reported.py integer-mean 2.29 7` for the unweighted mean of seven observed integer scores. For a two-sided Z test with an upper bound on P, try `python scripts/check_reported.py z 8.50 "2.2 × 10⁻¹⁶" --relation lt --tail two`. Both synthetic examples should return `compatible`.

For a two-sided Wald interval computed on the log scale and reported as ratios, run `python scripts/check_reported.py wald-ci 1.20 0.80 1.80 --scale log`. The expected status is `compatible`. This check requires a documented method and scale and evaluates only the center of the interval.
