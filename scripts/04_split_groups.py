# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/04_split_groups.py
import os
import yaml
import pandas as pd

ETY       = "data/processed/etymology_standard_1.xlsx"
OVERALL   = "data/processed/Overall_1.xlsx"
LANG_YAML = "configs/language_groups.yaml"

OUT_G1       = "data/processed/Group1.xlsx"
OUT_G2       = "data/processed/Group2.xlsx"
OUT_UNKNOWN  = "outputs/Group_unknown_review.xlsx"
OUT_EVIDENCE = "outputs/etymology_entry_source.xlsx"

# reltype 优先级：越靠前越优先用于判断“进入英语时的来源”
REL_PRIORITY = {
    "borrowed": 0,
    "inherited": 1,
    "derived": 2,
    "compound": 3,
    "cognate": 4,
}


def load_language_groups(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)["groups"]


def map_language(lang, groups):
    if pd.isna(lang) or str(lang).strip() == "":
        return "unknown"
    s = str(lang).strip().lower()

    # 1. 精确匹配
    for group, spec in groups.items():
        for x in spec.get("exact", []):
            if s == x.lower():
                return group

    # 2. 包含匹配
    for group, spec in groups.items():
        for kw in spec.get("contains", []):
            if kw.lower() in s:
                return group

    return "other"


def infer_entry_source(rows):
    """对一个英语 term 的所有词源关系，按 reltype 优先级选一条作为进入英语的来源。"""
    rows = rows.copy()
    rows["priority"] = rows["reltype"].map(REL_PRIORITY).fillna(99)
    rows = rows.sort_values("priority")
    for _, r in rows.iterrows():
        if pd.notna(r["related_lang"]) and str(r["related_lang"]).strip() != "":
            return pd.Series({
                "source_lang":   r["related_lang"],
                "source_reltype": r["reltype"],
                "source_term":   r["related_term"],
            })
    return pd.Series({
        "source_lang": None,
        "source_reltype": None,
        "source_term": None,
    })


def main():
    os.makedirs("outputs", exist_ok=True)

    print("读取 etymology_standard_1.xlsx ...")
    ety = pd.read_excel(ETY, dtype=str)
    ety = ety[ety["lang"].str.lower() == "english"].copy()

    print(f"英语词源关系行数: {len(ety)}")

    # 1. 按 term_id 聚合，推断进入英语的来源
    entry_source = (
        ety.groupby("term_id", group_keys=False)
           .apply(infer_entry_source)
           .reset_index()
    )

    # 2. 补上 term（英语词形）
    term_map = ety[["term_id", "term"]].drop_duplicates("term_id")
    entry_source = entry_source.merge(term_map, on="term_id", how="left")

    # 3. 映射到语言大类
    groups = load_language_groups(LANG_YAML)
    entry_source["source_group"] = entry_source["source_lang"].apply(
        lambda x: map_language(x, groups)
    )

    entry_source.to_excel(OUT_EVIDENCE, index=False)
    print(f"来源推断表: {OUT_EVIDENCE}")

    # 4. 与 Overall_1 匹配
    overall = pd.read_excel(OVERALL, dtype=str)
    overall["word_lower"] = overall["word"].str.lower()
    entry_source["term_lower"] = entry_source["term"].str.lower()

    merged = overall.merge(
        entry_source,
        left_on="word_lower",
        right_on="term_lower",
        how="left",
    )

    # 5. 分组
    # Group2 = 罗曼-希腊语
    group2 = merged[merged["source_group"] == "romance_greek"].copy()

    # Group1 = 非罗曼-希腊语（日耳曼 + 其他非罗曼-希腊来源 + pie）
    group1 = merged[~merged["source_group"].isin(["romance_greek"])].copy()

    # unknown / other 单独出表复核
    unknown = merged[
        merged["source_group"].isin(["unknown", "other"]) |
        merged["source_group"].isna()
    ].copy()

    # 输出只保留 word 列（保持和你原来流程一致）
    group1[["word"]].drop_duplicates().to_excel(OUT_G1, index=False)
    group2[["word"]].drop_duplicates().to_excel(OUT_G2, index=False)
    unknown[["word", "source_lang", "source_group"]] \
        .drop_duplicates().to_excel(OUT_UNKNOWN, index=False)

    print(f"Group1.xlsx: {len(group1)} 行")
    print(f"Group2.xlsx: {len(group2)} 行")
    print(f"unknown 复核文件: {OUT_UNKNOWN}（{len(unknown)} 行）")


if __name__ == "__main__":
    main()