# 方法论

本文档描述英语词汇词源分类与词族合并的完整流程。

## 一、英语单词词源分类标准

### 数据来源

- 文件名：`etymology.csv`
- 来源：https://github.com/droher/etymology-db
- 授权：Apache License 2.0
- 规模：约 350 万条多语言词源关系

### 保留列

从原始文件中筛选 `lang == english`，保留以下 7 列：

| 列 | 作用 |
|---|---|
| term_id | 英语词条 ID，用于聚合同一个词 |
| lang | 语言，只保留 english |
| term | 英语词形 |
| reltype | 词源关系类型（borrowed / inherited / derived 等） |
| related_term_id | 相关词 ID |
| related_lang | 相关词语言，用于判断来源大类 |
| related_term | 相关词词形，例如拉丁语 mittere |

输出：`etymology_standard_1.xlsx`（约 918980 行）。

## 二、词族归类标准

### 数据来源

- 文件名：`BNC_COCA_lists.xlsx`
- 来源：https://www.eapfoundation.com/vocab/general/bnccoca/
- 定义：BNC/COCA 词族表，含 Bauer & Nation 词族分类 6 个等级，覆盖 COCA/BNC 前 25000 个词族

### 处理

- 删除所有频率数字和括号
- 输出：`BNC_COCA_lists_standard_1.xlsx`

参考：Nation, I.S.P. (2016) *Making and Using Word Lists for Language Learning and Testing*. Amsterdam: John Benjamins.

## 三、数据准备

四个词表：

| 数据 | 来源 |
|---|---|
| NAWL | https://www.eapfoundation.com/vocab/academic/nawl/ |
| AWL | https://www.eapfoundation.com/vocab/academic/awllists/ |
| NGSL | https://www.newgeneralservicelist.com/new-general-service-list |
| Oxford 5000 | https://www.oxfordlearnersdictionaries.com/external/pdf/wordlists/oxford-3000-5000/The_Oxford_5000.pdf |

## 四、自动化处理

1. 合并四个数据集并去重 → `Overall.xlsx`
2. 英式转美式、去屈折变化、保留派生变化 → `Overall_1.xlsx`（6033 词形）
3. 以 `etymology_standard_1.xlsx` 为基准，按传入英语时的源语言分类：
   - 日耳曼系词、非罗曼希腊词 → `Group1.xlsx`（约 2049 词）
   - 罗曼希腊词汇 → `Group2.xlsx`（约 3984 词）
4. 以 `BNC_COCA_lists_standard_1.xlsx` 为基准进行词族合并：
   - `Group1_family.xlsx`（约 1028 词族）
   - `Group2_family.xlsx`（约 1876 词族）

### 分类关键

- 按 `term_id` 聚合，不能逐行分类
- 用 `reltype` 优先级判断进入英语时的直接来源：borrowed > inherited > derived > compound > cognate
- 将 `related_lang` 的 1000 多种语言映射到少数大类，见 `configs/language_groups.yaml`

## 五、Group2_family 词族二次合并

- 原有合并规则过于严谨，部分词根相同、前后缀不同的词未归入同一词族
- 自动多次尝试未果，采用人工二次复核
- 人工判断结果记录在 `outputs/merge_candidates_group2.xlsx` 的 `decision` 列

## 六、词根语义聚类

- `Group2_family.xlsx` 共有 821 个拉丁/法语/希腊词根
- 依据认知顺序与词根语义，将词根分为 8 类：
  - 物理动作
  - 程度与性状
  - 时空与数量
  - 客观限定
  - 生命活动
  - 社会关系
  - 人的智慧性
  - 环境与物质
- 词根与语义的映射见 `configs/root_lexicon.yaml` 和 `configs/semantic_categories.yaml`
- 最终输出 Demo