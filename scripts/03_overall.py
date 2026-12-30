# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Rights-Reserved: TDM reserved under EU 2019/790 Art. 4(3), subject to LICENSE
# scripts/03_overall.py
import os
import pandas as pd

NAWL   = "data/raw/NAWL.xlsx"
AWL    = "data/raw/AWL.xlsx"
NGSL   = "data/raw/NGSL.xlsx"
OXFORD = "data/raw/Oxford_5000.xlsx"

OUT_RAW   = "data/processed/Overall.xlsx"
OUT_CLEAN = "data/processed/Overall_1.xlsx"
OUT_REVIEW = "outputs/Overall_1_review.xlsx"


# ---------- 英式 → 美式 常见映射 ----------
BRITISH_TO_AMERICAN = {
    "colour": "color", "colours": "colors", "coloured": "colored",
    "centre": "center", "centres": "centers", "centred": "centered",
    "metre": "meter", "metres": "meters",
    "litre": "liter", "litres": "liters",
    "theatre": "theater", "theatres": "theaters",
    "organise": "organize", "organised": "organized",
    "organising": "organizing", "organisation": "organization",
    "organisations": "organizations",
    "realise": "realize", "realised": "realized", "realising": "realizing",
    "recognise": "recognize", "recognised": "recognized",
    "recognising": "recognizing",
    "analyse": "analyze", "analysed": "analyzed", "analysing": "analyzing",
    "catalogue": "catalog", "catalogues": "catalogs",
    "dialogue": "dialog", "dialogues": "dialogs",
    "labour": "labor", "labours": "labors",
    "favour": "favor", "favours": "favors", "favoured": "favored",
    "honour": "honor", "honours": "honors", "honoured": "honored",
    "behaviour": "behavior", "behaviours": "behaviors",
    "humour": "humor",
    "neighbour": "neighbor", "neighbours": "neighbors",
    "rumour": "rumor", "vapour": "vapor",
    "cancelled": "canceled", "cancelling": "canceling",
    "modelling": "modeling", "modelled": "modeled",
    "fuelled": "fueled", "fuelling": "fueling",
    "programme": "program", "programmes": "programs",
    "defence": "defense", "offence": "offense",
    "licence": "license", "practise": "practice",
    "grey": "gray", "plough": "plow", "draught": "draft",
    "cheque": "check", "tyre": "tire", "aeroplane": "airplane",
    "aluminium": "aluminum", "jewellery": "jewelry",
    "storey": "story", "storeys": "stories",
    "mould": "mold", "smoulder": "smolder", "sceptic": "skeptic",
    "kerb": "curb", "manoeuvre": "maneuver", "mediaeval": "medieval",
    "gaol": "jail", "pyjamas": "pajamas",
}


# ---------- 派生后缀（保留，不视为屈折） ----------
DERIVATIONAL_SUFFIXES = (
    "ment", "ness", "tion", "sion", "ation", "ition",
    "able", "ible", "ful", "less", "ous", "ious", "eous",
    "ive", "ative", "itive", "al", "ial", "ical",
    "ance", "ence", "ancy", "ency",
    "er", "or", "ist", "ism", "ity", "ty",
    "ly", "hood", "ship", "ward", "wise",
    "ify", "ish", "like", "age", "ee", "eer", "ian", "ic",
)


def is_derivational(word: str) -> bool:
    w = word.lower()
    return any(w.endswith(s) for s in DERIVATIONAL_SUFFIXES)


# ---------- 不规则词表 ----------
IRREGULAR = {
    "children": "child", "men": "man", "women": "woman",
    "feet": "foot", "teeth": "tooth", "geese": "goose",
    "mice": "mouse", "lice": "louse",
    "went": "go", "gone": "go", "goes": "go",
    "did": "do", "done": "do", "does": "do",
    "was": "be", "were": "be", "been": "be",
    "am": "be", "is": "be", "are": "be",
    "had": "have", "has": "have",
    "said": "say", "made": "make",
    "took": "take", "taken": "take",
    "came": "come", "saw": "see", "seen": "see",
    "got": "get", "gotten": "get",
    "gave": "give", "given": "give",
    "found": "find", "thought": "think", "told": "tell",
    "became": "become", "left": "leave", "felt": "feel",
    "put": "put", "brought": "bring",
    "began": "begin", "begun": "begin",
    "kept": "keep", "held": "hold",
    "wrote": "write", "written": "write",
    "stood": "stand", "heard": "hear",
    "let": "let", "meant": "mean", "set": "set", "met": "meet",
    "ran": "run", "paid": "pay", "sat": "sit",
    "spoke": "speak", "spoken": "speak",
    "led": "lead", "grew": "grow", "grown": "grow",
    "lost": "lose", "fell": "fall", "fallen": "fall",
    "sent": "send", "built": "build", "understood": "understand",
    "drew": "draw", "drawn": "draw",
    "broke": "break", "broken": "break",
    "spent": "spend", "cut": "cut",
    "rose": "rise", "risen": "rise",
    "drove": "drive", "driven": "drive",
    "bought": "buy", "wore": "wear", "worn": "wear",
    "chose": "choose", "chosen": "choose",
    "ate": "eat", "eaten": "eat",
    "fought": "fight", "slept": "sleep", "taught": "teach",
    "caught": "catch", "flew": "fly", "flown": "fly",
    "threw": "throw", "thrown": "throw", "sold": "sell",
    "hung": "hang", "sang": "sing", "sung": "sing",
    "drank": "drink", "drunk": "drink",
    "swam": "swim", "swum": "swim",
    "rang": "ring", "rung": "ring",
    "hurt": "hurt", "hit": "hit", "read": "read",
    "beat": "beat", "beaten": "beat",
}


def to_american(word: str) -> str:
    w = word.lower()
    if w in BRITISH_TO_AMERICAN:
        return BRITISH_TO_AMERICAN[w]
    # 常见后缀规则
    if w.endswith("isation") and len(w) > 7:
        return w[:-7] + "ization"
    if w.endswith("ise") and len(w) > 4:
        return w[:-3] + "ize"
    if w.endswith("iser") and len(w) > 5:
        return w[:-4] + "izer"
    if w.endswith("our") and len(w) > 4:
        # colour -> color（有例外，靠白名单兜底）
        return w[:-2]
    return w


def lemmatize(word: str) -> str:
    """把屈折形式还原到基础形式。仅做保守规则，避免误删。"""
    w = word.lower()
    if w in IRREGULAR:
        return IRREGULAR[w]

    # -ies -> -y
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    # -es
    if w.endswith("es") and len(w) > 3 and not w.endswith("ses"):
        return w[:-2]
    # -s
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    # -ied -> -y
    if w.endswith("ied") and len(w) > 4:
        return w[:-3] + "y"
    # -ed
    if w.endswith("ed") and len(w) > 3:
        base = w[:-2]
        if len(base) >= 2 and base[-1] == base[-2]:
            return base[:-1]
        return base
    # -ing
    if w.endswith("ing") and len(w) > 4:
        base = w[:-3]
        if len(base) >= 2 and base[-1] == base[-2]:
            return base[:-1]
        return base
    return w


def load_words(path):
    df = pd.read_excel(path, header=None, dtype=str)
    words = []
    for x in df.values.ravel():
        if pd.notna(x):
            s = str(x).strip()
            # 只保留纯字母词（含空格/连字符的先放过）
            if s and not s.isdigit():
                words.append(s)
    return words


def main():
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("outputs", exist_ok=True)

    # 1. 合并 + 去重
    all_words = []
    for p in [NAWL, AWL, NGSL, OXFORD]:
        all_words.extend(load_words(p))

    words = sorted(set(w.lower() for w in all_words))
    pd.DataFrame({"word": words}).to_excel(OUT_RAW, index=False)
    print(f"Overall.xlsx: {len(words)} 词")

    # 2. 英式转美式 + 屈折还原
    base_set = set(words)
    cleaned = set()
    review = []

    for w in words:
        w_am = to_american(w)

        # 是否明显屈折形式
        is_inflected = (
            not is_derivational(w_am)
            and w_am.endswith(("s", "es", "ed", "ing"))
        )

        if is_inflected:
            lemma = lemmatize(w_am)
            if lemma in base_set:
                # 屈折形式，基础形式在词表里 → 丢弃
                continue
            elif lemma != w_am:
                # 屈折形式，但基础形式不在词表里 → 记录并丢弃
                review.append({"original": w, "american": w_am, "lemma": lemma})
                continue

        cleaned.add(w_am)

    cleaned = sorted(cleaned)
    pd.DataFrame({"word": cleaned}).to_excel(OUT_CLEAN, index=False)
    print(f"Overall_1.xlsx: {len(cleaned)} 词")

    if review:
        pd.DataFrame(review).to_excel(OUT_REVIEW, index=False)
        print(f"人工复核文件: {OUT_REVIEW}（{len(review)} 行）")


if __name__ == "__main__":
    main()