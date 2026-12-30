# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/09_export_demo.py
import os
import yaml
import pandas as pd
from openpyxl import load_workbook

ROMANCE_SEM = "outputs/Group2_family_semantic.xlsx"
GERMANIC    = "data/processed/Group1_family.xlsx"
ROOT_YAML   = "configs/root_lexicon.yaml"

OUT_DEMO = "outputs/Demo_generated.xlsx"


def load_yaml(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def match_affix(word, affixes):
    """返回命中的第一个词缀 key（按长度降序）。"""
    w = word.lower()
    for a in sorted(affixes.keys(), key=len, reverse=True):
        if w.startswith(a):
            return a
    return ""


def match_suffix(word, suffixes):
    w = word.lower()
    for s in sorted(suffixes.keys(), key=len, reverse=True):
        if w.endswith(s):
            return s
    return ""


def main():
    os.makedirs("outputs", exist_ok=True)
    cfg = load_yaml(ROOT_YAML)
    prefixes = cfg.get("prefixes", {})
    suffixes = cfg.get("suffixes", {})

    # ---------- Sheet1: 罗曼-希腊主力 ----------
    rom = pd.read_excel(ROMANCE_SEM, dtype=str)
    rom["headword"] = rom["headword"].str.strip().str.lower()
    rom["members"]  = rom["members"].fillna("")

    rows1 = []
    for _, r in rom.iterrows():
        head = r["headword"]
        pref = match_affix(head, prefixes)
        suf  = match_suffix(head, suffixes)
        rows1.append({
            "semantic_category": r.get("semantic_category") or "",
            "member_count":      "",  # 公式后面写
            "headword":          head,
            "members":           r["members"],
            "gloss":             "",  # 人工填
            "prefix":            pref,
            "prefix_meaning":    prefixes.get(pref, ""),
            "root":              r.get("root") or "",
            "root_meaning":      r.get("root_meaning") or "",
            "suffix":            suf,
            "suffix_meaning":    suffixes.get(suf, ""),
        })
    df1 = pd.DataFrame(rows1)

    # ---------- Sheet2: 日耳曼词 ----------
    ger = pd.read_excel(GERMANIC, dtype=str)
    ger["headword"] = ger["headword"].str.strip().str.lower()
    ger["members"]  = ger["members"].fillna("")
    rows2 = []
    for _, r in ger.iterrows():
        rows2.append({
            "member_count": "",
            "headword":     r["headword"],
            "members":      r["members"],
            "gloss":        "",
        })
    df2 = pd.DataFrame(rows2)

    # ---------- 写 Excel ----------
    with pd.ExcelWriter(OUT_DEMO, engine="openpyxl") as w:
        df1.to_excel(w, sheet_name="罗曼-希腊主力", index=False)
        df2.to_excel(w, sheet_name="日耳曼词", index=False)

    # ---------- 写公式 ----------
    wb = load_workbook(OUT_DEMO)

    ws1 = wb["罗曼-希腊主力"]
    for r in range(2, ws1.max_row + 1):
        ws1.cell(row=r, column=2).value = (
            f'=LEN(D{r})-LEN(SUBSTITUTE(D{r},",",""))+1'
        )

    ws2 = wb["日耳曼词"]
    for r in range(2, ws2.max_row + 1):
        ws2.cell(row=r, column=1).value = (
            f'=LEN(C{r})-LEN(SUBSTITUTE(C{r},",",""))+1'
        )

    wb.save(OUT_DEMO)
    print(f"Demo 导出: {OUT_DEMO}")
    print(f"罗曼-希腊主力: {len(df1)} 行")
    print(f"日耳曼词: {len(df2)} 行")


if __name__ == "__main__":
    main()