# MedStat Auditor

MedStat Auditor 是用于 WorkBuddy 的医学论文统计学与专业方法审查技能，支持单篇和批量审查。

v2.5.0 新增诊断研究四格表复核。对有明确参考标准的未加权四格表，可以逐项核对灵敏度、特异度、阳性预测值、阴性预测值和总体准确率。每项列出实际分子和分母，分母为零时单独提示。

也可复核人数百分比、整数评分的算术均值、双侧 Wald 置信区间中心，以及 `P < 2.2 × 10⁻¹⁶` 和 `P < 2.2e-16` 这两种写法的 Z 检验。适用条件与虚构示例见[数值复核指引](medstat-auditor/references/reported_number_checks.md)。

1. 下载 [WorkBuddy v2.5.0 安装包](packages/MedStat_Auditor_WorkBuddy_2_5_0.zip?raw=true)。
2. 在 WorkBuddy 中打开 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，导入 ZIP。
3. 在 **已安装 → 用户自定义** 中打开 **医学论文统计学与专业方法审查**，点 **去试试**。

在审查报告末尾输入 **纠正这条判断** 或 **补报一个漏检**，并说明发现编号或原文位置。向维护者贡献案例时，请在[私有反馈表](https://medstat-auditor-feedback.neighborlyseal.chatgpt.site/)提交虚构示例。表单内容仅维护者可读。请将稿件、原始数据及患者资料留在自己的审查环境。

[安装指南 / Installation guide](INSTALL_CN_EN.md)
