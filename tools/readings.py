"""由句子推出 zrm（自然码双拼）和 pinyin（全拼）两列，或者检查数据文件里这两列是否和推导结果一致。

读音来自 pypinyin 的 lazy_pinyin（Style.NORMAL，ü 写成 v）。数据文件用 pypinyin 0.55.0 生成。

用法：
  uv run --with pypinyin==0.55.0 python tools/readings.py 句子 ...        # 打印推导结果
  uv run --with pypinyin==0.55.0 python tools/readings.py --check data/nova-eval.tsv
"""
import csv
import sys

from pypinyin import Style, lazy_pinyin

# 自然码韵母键位
FINAL = {
    "iu": "q", "ia": "w", "ua": "w", "uan": "r", "van": "r", "ue": "t", "ve": "t",
    "ing": "y", "uai": "y", "uo": "o", "o": "o", "un": "p", "vn": "p", "ong": "s",
    "iong": "s", "iang": "d", "uang": "d", "en": "f", "eng": "g", "ang": "h",
    "an": "j", "ao": "k", "ai": "l", "ei": "z", "ie": "x", "iao": "c", "ui": "v",
    "v": "v", "ou": "b", "in": "n", "ian": "m", "a": "a", "e": "e", "i": "i", "u": "u",
}
# 零声母音节
ZERO = {"a": "aa", "ai": "ai", "an": "an", "ang": "ah", "ao": "ao", "e": "ee", "ei": "ei",
        "en": "en", "eng": "eg", "er": "er", "o": "oo", "ou": "ou"}


def zrm(py):
    """一个全拼音节转成两个键的自然码；转不了返回 None。"""
    py = py.replace("ü", "v")
    if py in ZERO:
        return ZERO[py]
    for ini, key in (("zh", "v"), ("ch", "i"), ("sh", "u")):
        if py.startswith(ini):
            rest = py[2:]
            return key + FINAL[rest] if rest in FINAL else None
    ini, rest = py[0], py[1:]
    if ini in "jqxy" and rest.startswith("u"):  # ju 实为 jü
        rest = "v" + rest[1:]
        rest = {"v": "u", "ve": "ve", "van": "van", "vn": "vn"}.get(rest, rest)
    if ini == "y" and rest in ("v", "u"):
        rest = "u"
    if rest not in FINAL:
        return None
    return ini + FINAL[rest]


def readings(sentence):
    """返回 (zrm, pinyin)。pinyin 是空格分隔的全拼音节。"""
    syl = lazy_pinyin(sentence, style=Style.NORMAL, v_to_u=False)
    codes = [zrm(s) for s in syl]
    if len(syl) != len(sentence) or any(c is None or len(c) != 2 for c in codes):
        return None
    return "".join(codes), " ".join(syl)


def check(path):
    bad = n = 0
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            n += 1
            got = readings(row["sentence"])
            if got != (row["zrm"], row["pinyin"]):
                bad += 1
                print(f"{row['id']}\t{row['sentence']}\t{row['zrm']}\t{row['pinyin']}\t推导结果 {got}")
    print(f"{n} 行，不一致 {bad} 行", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--check"]:
        sys.exit(check(sys.argv[2]))
    for s in sys.argv[1:]:
        print(s, *(readings(s) or ("无法转换",)), sep="\t")
