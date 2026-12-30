# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/01_etymology_standard.py
import os
import pandas as pd

INPUT = "data/raw/etymology.csv"
OUTPUT = "data/processed/etymology_standard_1.xlsx"

# version1.2 中保留的 7 列
KEEP_COLS = [
    "term_id",
    "lang",
    "term",
    "reltype",
    "related_term_id",
    "related_lang",
    "related_term",
]

def main():
    os.makedirs("data/processed", exist_ok=True)

    print("读取 etymology.csv ...")
    df = pd.read_csv(INPUT, dtype=str, low_memory=False)
    print(f"原始行数: {len(df)}")

    # 只保留 lang == english（大小写不敏感）
    df = df[df["lang"].str.lower() == "english"].copy()
    print(f"英语行数: {len(df)}")

    # 只保留 7 列
    missing = [c for c in KEEP_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"etymology.csv 缺少列: {missing}")
    df = df[KEEP_COLS]

    # 删除完全重复行
    df = df.drop_duplicates()

    df.to_excel(OUTPUT, index=False)
    print(f"已输出 {OUTPUT}，共 {len(df)} 行")


if __name__ == "__main__":
    main()