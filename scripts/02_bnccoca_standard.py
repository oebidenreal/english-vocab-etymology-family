# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/02_bnccoca_standard.py
import os
import re
import pandas as pd

INPUT = "data/raw/BNC_COCA_lists.xlsx"
OUTPUT = "data/processed/BNC_COCA_lists_standard_1.xlsx"

# 去掉数字、括号、方括号、花括号
CLEAN_RE = re.compile(r"[\(\)\[\]\{\}<>]|\d+")

def clean_cell(x):
    if pd.isna(x):
        return None
    s = CLEAN_RE.sub("", str(x))
    s = s.strip()
    return s if s else None

def main():
    os.makedirs("data/processed", exist_ok=True)

    print("读取 BNC_COCA_lists.xlsx ...")
    # header=None，因为原表结构不规整，每行是一个词族
    df = pd.read_excel(INPUT, header=None, dtype=str)
    print(f"原始行数: {len(df)}, 列数: {len(df.columns)}")

    df = df.map(clean_cell)

    df.to_excel(OUTPUT, index=False, header=False)
    print(f"已输出 {OUTPUT}")


if __name__ == "__main__":
    main()