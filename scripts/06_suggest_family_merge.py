# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/06_suggest_family_merge.py
import os
import re
import yaml
import pandas as pd

IN_FAMILY = "data/processed/Group2_family.xlsx"
ROOT_YAML = "configs/root_lexicon.yaml"

OUT_CANDIDATES = "outputs/merge_candidates_group2.xlsx"
OUT_WITH_ROOT  = "outputs/Group2_family_with_root.xlsx"


def load_roots(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)["roots"]


def build_root_index(roots):
    """把每个词根的所有 form 展平成 {form: root_name}，按长度降序优先匹配。"""
    pairs = []
    for root, spec in roots.items():
        for form in spec.get("forms", []):
            pairs.append((form.lower(), root))
    # 长的 form 优先
    pairs.sort(key=lambda x: -len(x[0]))
    return pairs


def guess_root(word, root_pairs):
    w = word.lower()
    for form, root in root_pairs:
        if w.startswith(form):
            return root, form
    for form, root in root_pairs:
        if form in w:
            return root, form
    return None, None


def main():
    os.makedirs("outputs", exist_ok=True)

    print("读取 Group2_family.xlsx ...")
    fam = pd.read_excel(IN_FAMILY, dtype=str)
    fam["headword"] = fam["headword"].str.strip().str.lower()
    fam["members"] = fam["members"].fillna("")

    roots = load_roots(ROOT_YAML)
    root_pairs = build_root_index(roots)

    fam["root"], fam["matched_form"] = zip(
        *fam["headword"].apply(lambda w: guess_root(w, root_pairs))
    )

    fam.to_excel(OUT_WITH_ROOT, index=False)
    print(f"带词根结果: {OUT_WITH_ROOT}")

    # 按 root 聚合，生成候选合并组
    candidate_rows = []
    for root, grp in fam.groupby("root"):
        if pd.isna(root) or len(grp) < 2:
            continue
        candidate_rows.append({
            "root": root,
            "root_meaning": roots[root]["meaning"],
            "family_count": len(grp),
            "headwords": " | ".join(sorted(grp["headword"])),
            "members": " | ".join(sorted(
                m for members in grp["members"] for m in members.split(",") if m
            )),
            "decision": "pending",   # 人工填：merge / keep / split
        })

    cand = pd.DataFrame(candidate_rows).sort_values(
        by="family_count", ascending=False
    )
    cand.to_excel(OUT_CANDIDATES, index=False)
    print(f"二次合并候选: {OUT_CANDIDATES}（{len(cand)} 组）")


if __name__ == "__main__":
    main()