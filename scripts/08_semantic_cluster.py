# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/08_semantic_cluster.py
import os
import yaml
import pandas as pd

IN_MERGED  = "data/processed/Group2_family_merged.xlsx"
ROOT_YAML  = "configs/root_lexicon.yaml"
SEM_YAML   = "configs/semantic_categories.yaml"

OUT_CLUSTER = "outputs/Group2_family_semantic.xlsx"


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_root_index(roots):
    pairs = []
    for root, spec in roots.items():
        for form in spec.get("forms", []):
            pairs.append((form.lower(), root))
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

    fam = pd.read_excel(IN_MERGED, dtype=str)
    fam["headword"] = fam["headword"].str.strip().str.lower()
    fam["members"] = fam["members"].fillna("")

    roots = load_yaml(ROOT_YAML)["roots"]
    sem   = load_yaml(SEM_YAML)["categories"]

    root_pairs = build_root_index(roots)

    # 词根 -> 语义大类
    root_to_cat = {}
    for cat, spec in sem.items():
        for r in spec.get("roots", []):
            root_to_cat[r] = cat

    fam["root"], fam["matched_form"] = zip(
        *fam["headword"].apply(lambda w: guess_root(w, root_pairs))
    )
    fam["root_meaning"] = fam["root"].map(
        lambda r: roots[r]["meaning"] if r in roots else None
    )
    fam["semantic_category"] = fam["root"].map(root_to_cat)

    fam.to_excel(OUT_CLUSTER, index=False)
    print(f"语义聚类: {OUT_CLUSTER}")

    # 统计
    print(fam["semantic_category"].value_counts(dropna=False))


if __name__ == "__main__":
    main()