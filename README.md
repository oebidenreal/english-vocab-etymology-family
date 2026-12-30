# english-vocab-etymology-family

[![License: MITNC-1.1](https://img.shields.io/badge/License-MITNC--1.1-red.svg)](LICENSE)

基于 etymology-db 与 BNC/COCA 词族标准，对 NAWL、AWL、NGSL、Oxford 5000 进行词源分类、词族合并与词根语义聚类的可复现数据流水线。

## 项目目标

- 按「传入英语时的源语言」把英语词分为日耳曼系词与罗曼-希腊系词
- 基于 BNC/COCA 词族标准进行词族合并
- 对罗曼-希腊系词族进行词根语义聚类
- 输出可用于学习与研究的 Excel 结果

## 方法流程

1. 从 `etymology.csv` 筛选 `lang == english`，保留 7 列 → `etymology_standard_1.xlsx`
2. 清理 `BNC_COCA_lists.xlsx` 中的频率数字和括号 → `BNC_COCA_lists_standard_1.xlsx`
3. 合并 NAWL / AWL / NGSL / Oxford 5000 并去重 → `Overall.xlsx`
4. 英式转美式、去屈折变化 → `Overall_1.xlsx`
5. 按进入英语时的源语言分类 → `Group1.xlsx` / `Group2.xlsx`
6. 词族合并 → `Group1_family.xlsx` / `Group2_family.xlsx`
7. Group2 词族二次合并（人工复核）
8. 词根语义聚类，导出 Demo

## 目录结构

```text
├─ README.md
├─ LICENSE
├─ DATA_LICENSE.md
├─ requirements.txt
├─ .gitignore
├─ configs/
│  ├─ language_groups.yaml
│  ├─ root_lexicon.yaml
│  └─ semantic_categories.yaml
├─ data/
│  ├─ raw/          # 原始数据（不上传，见 data/raw/README.md）
│  └─ processed/    # 中间结果
├─ docs/
│  └─ methodology.md
├─ outputs/
│  └─ Demo_generated.xlsx
└─ scripts/
   ├─ 01_etymology_standard.py
   ├─ 02_bnccoca_standard.py
   ├─ 03_overall.py
   ├─ 04_split_groups.py
   ├─ 05_family_merge.py
   ├─ 06_suggest_family_merge.py
   ├─ 07_apply_merge.py
   ├─ 08_semantic_cluster.py
   └─ 09_export_demo.py
```

## 数据来源

| 数据 | 来源 | 授权 |
|---|---|---|
| etymology-db | https://github.com/droher/etymology-db | Apache-2.0 |
| BNC/COCA lists | https://www.eapfoundation.com/vocab/general/bnccoca/ | 见官网 |
| NAWL | https://www.eapfoundation.com/vocab/academic/nawl/ | 见官网 |
| AWL | https://www.eapfoundation.com/vocab/academic/awllists/ | 见官网 |
| NGSL | https://www.newgeneralservicelist.com/new-general-service-list | 见官网 |
| Oxford 5000 | https://www.oxfordlearnersdictionaries.com/external/pdf/wordlists/oxford-3000-5000/The_Oxford_5000.pdf | 见官网 |

原始数据不上传，下载方式见 `data/raw/README.md`。

## 运行

```bash
pip install -r requirements.txt

python scripts/01_etymology_standard.py
python scripts/02_bnccoca_standard.py
python scripts/03_overall.py
python scripts/04_split_groups.py
python scripts/05_family_merge.py
python scripts/06_suggest_family_merge.py
# 人工填 outputs/merge_candidates_group2.xlsx 的 decision 列
python scripts/07_apply_merge.py
python scripts/08_semantic_cluster.py
python scripts/09_export_demo.py
```

## 授权协议

本仓库原创代码、词源配置文件与文档均采用 **MIT + No Capture License (`MITNC-1.1`)**（SPDX 标识：`LicenseRef-MITNC-1.1`），详见 [LICENSE](LICENSE)。

第三方原始数据集的授权与使用边界详见 [DATA_LICENSE.md](DATA_LICENSE.md)。
