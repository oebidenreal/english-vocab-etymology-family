# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/05_family_merge.py
import os
import pandas as pd

BNC = "data/processed/BNC_COCA_lists_standard_1.xlsx"
G1  = "data/processed/Group1.xlsx"
G2  = "data/processed/Group2.xlsx"

OUT_G1_FAM = "data/processed/Group1_family.xlsx"
OUT_G2_FAM = "data/processed/Group2_family.xlsx"
OUT_REVIEW1 = "outputs/family_review_group1.xlsx"
OUT_REVIEW2 = "outputs/family_review_group2.xlsx"


def build_word_to_family(bnc_path):
    """BNC/COCA 每一行是一个词族，第一列是词族代表词。
    返回：
      word_to_family: {member: head}
      family_members: {head: set(members)}
    """
    df = pd.read_excel(bnc_path, header=None, dtype=str)
    word_to_family = {}
    family_members = {}

    for _, row in df.iterrows():
        cells = [
            str(x).strip().lower()
            for x in row
            if pd.notna(x) and str(x).strip()
        ]
        if not cells:
            continue
        head = cells[0]
        family_members.setdefault(head, set())
        for w in cells:
            word_to_family[w] = head
            family_members[head].add(w)

    return word_to_family, family_members


def merge_families(group_words, word_to_family):
    """把 group 里的词按词族聚合。不在 BNC 里的词自己成为一个词族。"""
    families = {}
    for w in group_words:
        w = str(w).strip().lower()
        head = word_to_family.get(w, w)
        families.setdefault(head, set()).add(w)
    return families


def families_to_df(families):
    rows = []
    for head, members in sorted(families.items()):
        members = sorted(members)
        rows.append({
            "headword": head,
            "members":  ",".join(members),
        })
    return pd.DataFrame(rows)


def main():
    os.makedirs("outputs", exist_ok=True)

    print("构建 BNC/COCA 词族映射 ...")
    word_to_family, _ = build_word_to_family(BNC)
    print(f"BNC 覆盖词形: {len(word_to_family)}")

    g1 = pd.read_excel(G1, dtype=str)["word"].dropna().tolist()
    g2 = pd.read_excel(G2, dtype=str)["word"].dropna().tolist()

    fam1 = merge_families(g1, word_to_family)
    fam2 = merge_families(g2, word_to_family)

    df1 = families_to_df(fam1)
    df2 = families_to_df(fam2)

    df1.to_excel(OUT_G1_FAM, index=False)
    df2.to_excel(OUT_G2_FAM, index=False)

    print(f"Group1_family.xlsx: {len(df1)} 词族")
    print(f"Group2_family.xlsx: {len(df2)} 词族")

    # 复核：BNC 里没找到词族的词
    unmatched1 = [w for w in g1 if str(w).lower() not in word_to_family]
    unmatched2 = [w for w in g2 if str(w).lower() not in word_to_family]

    pd.DataFrame({"word": pd.Series(unmatched1)}).to_excel(OUT_REVIEW1, index=False)
    pd.DataFrame({"word": pd.Series(unmatched2)}).to_excel(OUT_REVIEW2, index=False)

    print(f"Group1 未匹配: {len(unmatched1)} → {OUT_REVIEW1}")
    print(f"Group2 未匹配: {len(unmatched2)} → {OUT_REVIEW2}")


if __name__ == "__main__":
    main()