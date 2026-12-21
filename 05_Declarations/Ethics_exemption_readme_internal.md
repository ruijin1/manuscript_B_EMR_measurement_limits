> **B 稿适用说明（2026-12-21 更新）**：本文原为母稿（three-layer triangulation）伦理件说明。**B 稿已按路线 A 处理：正文、Declarations 与 cover letter 均不再引用 MIMIC 豁免件 `AF/SW-14/01.0`**，MIMIC 部分改用与 A 稿一致的 PhysioNet DUA + 去标识公开数据表述。该盖章件题名属 N1 稿（BPD 发生率），原文件仅留内部参考，不随 B 稿投稿。若日后改走路线 B，可再启用下方说明换出 B 稿题名盖章件；编号与出具日期须由伦理委员会真实出具，不得代填。

# 06_Ethics_documents — 先读这个

本目录放的是**伦理与合规佐证材料**。当前两份文件都是 **`_REFERENCE_` 前缀的参考件**——
**状态下不能直接随本篇投稿**，原因见下。

---

## 一、这两份文件是什么

| 文件 | 性质 |
|---|---|
| `_REFERENCE_AFSW-14-01.0_ethics-exemption_MIMIC-III.docx` | 本院医学伦理委员会出具的**免伦理审查声明**（英文版，可编辑） |
| `_REFERENCE_AFSW-14-01.0_ethics-exemption_stamped.pdf` | 同一份声明的**已盖章扫描件** |

**文件实质内容**（逐字取自 docx）：

- **文件编号**：`AF/SW-14/01.0`
- **出具机构**：Medical Ethics Committee, **Lianyungang Maternal and Child Health Hospital**
- **审查意见**：*"In accordance with international ethical guidelines (such as the Declaration of
  Helsinki and CIOMS International Ethical Guidelines) and relevant Chinese laws and regulations,
  research utilizing anonymized public data generally meets the criteria for exemption from ethical
  review. Therefore, this study does not require implementation of an ethical review."*
- **声明内容**：本类研究为**已公开、去标识化数据库的二次分析**，不涉及人体干预或生物样本采集；
  数据来自 **MIMIC-III Clinical Database v1.4**（经 PhysioNet 数据使用协议分发）；
  建库时已经 MIT IRB 与 BIDMC 临床研究委员会审查，按 HIPAA 安全港条款去标识；
  访问以完成 PhysioNet 培训与接受数据使用协议为前提（credentialed user record: **jin449378708**，
  接受日期 **31 March 2020**）。
- **日期**：作者签署 2026-09-22；伦理委员会出具 2026-09-23。

---

## 二、为什么不能直接投

两份文件的**声明标题写的是另一篇稿子**：

> *"Incidence of bronchopulmonary dysplasia and the diagnostic accuracy of administrative coding in
> neonates born before 32 weeks' gestation in a North American neonatal intensive care cohort."*

这是 **N1 稿（BPD 发生率）** 的题名，**不是**本篇（three-layer triangulation）的题名。
**伦理声明必须对应被投的稿件**，题名不符的声明件在编辑部审核时会被认定为「与稿件不匹配」。

---

## 三、可以怎么用（两条路，任选）

### 路线 A（推荐）：按本篇标题重新出具

本院的伦理文件编号体系是 **`AF/SW-14/01.0`**，即「医学伦理审查委员会标准表格 SW-14 第 01.0 版」。
**流程**：把 `_REFERENCE_….docx` 作为模板，**只替换标题那句**为本篇题名——

> *"Opposing maternal metabolic pathways, offspring birth weight, and the measurement limits of
> electronic records: a three-layer triangulation"*

其余正文（MIMIC-III 的豁免理由、PhysioNet 凭据记录）**逐字可用**，因为本篇的 MIMIC-III 层
与 N1 稿的 MIMIC-III 层是**同一数据库、同一凭据、同一豁免依据**。改完交伦理委员会盖章即可。

> ⚠ **这一步需要你在院内办理。我不会代你填写任何批号或日期**——伦理文件的编号与日期必须来自
> 真实出具，代填等于伪造文书。

### 路线 B：仅用 MIMIC-III 的说明，CHNN 单独办理

若伦理委员会不愿为「同一 MIMIC-III 分析的换题重出」，可退而用：
- **MIMIC-III 层**：稿件 Methods 已写清 PhysioNet 凭据路径（`jin449378708`，2020-03-31 接受），
  与**本院伦理委员会对该类数据二次分析不需审查的既有意见**（即本目录文件所载）；投稿时可把
  盖章件作为**佐证材料**上传，并说明题名差异（附一句：*this exemption was issued for a prior
  analysis of the same de-identified database under the same credential*）。
- **CHNN 层**：**必须另办**——本目录文件**完全不覆盖 CHNN**。见下。

---

## 四、CHNN 部分尚无任何伦理文件（这是两个 `[待填]` 的来源）

手稿里 Methods §Ethics 与 Additional information 各留了一处 CHNN 的 `[待填]`，需要：

1. **CHNN 原登记研究的伦理委员会名称与批号** —— 通常由中国新生儿协作网协调中心或其牵头单位
   出具；也可查你所签署的 CHNN 参与协议/数据返还说明中的伦理声明条款。
2. **本院对 site 072 站点返还数据二次分析的批准或豁免** —— 由本院伦理委员会出具。

**可用的线索**：桌面 `CHNN\data_return_notification 20251202.docx`（网络的数据返还通知）说明返还
范围是**本院 2019–2024 年上传的数据**，但**未含伦理批号**——批号需要向 CHNN 协调中心或本院
伦理委员会索取。

**口径纪律（务必遵守）**：CHNN 部分必须写成「**本院对网络返还的 site 072 站点数据的二次分析审批**」，
**不得**写成「对全国 CHNN 数据库的二次分析」——后者会与稿件中「no network-level data were
accessed」的声明冲突。

---

## 五、投稿时怎么处理本目录

| 情形 | 做法 |
|---|---|
| 已按路线 A 拿到本篇的盖章件 | 放进本目录（去掉 `_REFERENCE_` 前缀），作为 Ethical approval 附件上传 |
| 未拿到，只走路线 B | 把盖章参考件作为佐证上传，并在 Cover letter 或系统备注中说明题名差异 |
| 编辑部只要一个声明、不要附件 | 本目录文件**不随投**，仅确保手稿 Declaration 段措辞完整（现已完整，只差批号） |

---

*本说明基于 2026-10-07 对两份文件的内容逐字读取。文件编号、机构名、日期、凭据均取自原文，
未作任何推断或补写。*
