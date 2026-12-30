# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/07_apply_merge.py
import os
import pandas as pd

IN_FAMILY     = "data/processed/Group2_family.xlsx"
IN_CANDIDATES = "outputs/merge_candidates_group2.xlsx"

OUT_MERGED = "data/processed/Group2_family_merged.xlsx"
OUT_AUDIT  = "outputs/merge_audit_group2.xlsx"


def main():
    fam = pd.read_excel(IN_FAMILY, dtype=str)
    fam["headword"] = fam["headword"].str.strip().str.lower()
    fam["members"] = fam["members"].fillna("")

    cand = pd.read_excel(IN_CANDIDATES, dtype=str)

    # 只处理 decision == merge 的组
    to_merge = cand[cand["decision"].str.lower() == "merge"]

    merge_map = {}   # headword -> new_headword
    for _, row in to_merge.iterrows():
        headwords = [h.strip() for h in str(row["headwords"]).split("|") if h.strip()]
        if not headwords:
            continue
        new_head = headwords[0]   # 用第一个作为合并后的代表词
        for h in headwords:
            merge_map[h] = new_head

    # 应用合并
    merged = {}
    for _, row in fam.iterrows():
        head = row["headword"]
        new_head = merge_map.get(head, head)
        merged.setdefault(new_head, set())
        merged[new_head].add(head)
        for m in row["members"].split(","):
            m = m.strip()
            if m:
                merged[new_head].add(m)

    rows = []
    for head, members in sorted(merged.items()):
        members = sorted(members)
        rows.append({
            "headword": head,
            "members":  ",".join(members),
        })

    out = pd.DataFrame(rows)
    out.to_excel(OUT_MERGED, index=False)
    print(f"合并后 Group2_family_merged.xlsx: {len(out)} 词族")

    # 审计：哪些词族被合并了
    audit = pd.DataFrame([
        {"new_headword": k, "old_headword": v}
        for k, v in merge_map.items()
        if k != v
    ])
    audit.to_excel(OUT_AUDIT, index=False)
    print(f"合并审计: {OUT_AUDIT}")


if __name__ == "__main__":
    main()