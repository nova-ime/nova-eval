"""给整句输入结果打分。

用法：
  python3 -m nova_eval.score 输出文件 [--data data/nova-eval.tsv] [--strict] [--json]

输出文件两种写法任选（UTF-8）：
  1. 每行一句，共 6486 行，顺序和数据文件相同。
  2. 每行「id<TAB>上屏文字」，顺序不限；缺的 id 按空输出计分，并在结果里报出缺了多少。
文件里所有行都以「数字<TAB>」开头时按第 2 种读，否则按第 1 种读。
输出里的空白字符（含全角空格）会先删掉。

指标：
  整句全对：归一化后和标准句完全相同的句数 / 总句数
  字正确率：1 - 所有句子的编辑距离之和 / 所有标准句的字数之和
归一化：「其它」换成「其他」，然后 她、它 换成 他，地、得 换成 的。--strict 关掉归一化。
"""
import argparse
import csv
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

TABLE = str.maketrans({"她": "他", "它": "他", "地": "的", "得": "的"})
SPACE = re.compile(r"\s+")
ID_LINE = re.compile(r"^\d+\t")


def norm(s):
    return s.replace("其它", "其他").translate(TABLE)


def lev(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def default_data():
    here = Path(__file__).resolve().parent
    for p in (here / "nova-eval.tsv", here.parent / "data" / "nova-eval.tsv"):
        if p.exists():
            return p
    return None


def load_data(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def load_output(path, rows):
    with open(path, encoding="utf-8-sig") as f:
        lines = f.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = [l.rstrip("\r") for l in lines]
    if lines and all(ID_LINE.match(l) for l in lines):
        by_id = {}
        for l in lines:
            i, text = l.split("\t", 1)
            if i in by_id:
                sys.exit(f"错误：id {i} 出现了不止一次")
            by_id[i] = text
        known = {r["id"] for r in rows}
        extra = [i for i in by_id if i not in known]
        if extra:
            sys.exit(f"错误：数据里没有这些 id：{', '.join(extra[:10])}")
        missing = sum(1 for r in rows if r["id"] not in by_id)
        return [by_id.get(r["id"], "") for r in rows], missing
    if len(lines) != len(rows):
        sys.exit(f"错误：输出有 {len(lines)} 行，数据有 {len(rows)} 句。逐行格式必须一一对应；"
                 "只测一部分时请用「id<TAB>文字」格式。")
    return lines, 0


def score(rows, outputs, strict=False):
    f = (lambda s: s) if strict else norm
    total = [0, 0, 0, 0]  # 句数, 全对, 编辑距离和, 字数和
    dom = OrderedDict()
    for r, out in zip(rows, outputs):
        g, p = f(r["sentence"]), f(SPACE.sub("", out))
        e = lev(p, g)
        for acc in (total, dom.setdefault(r["domain"], [0, 0, 0, 0])):
            acc[0] += 1
            acc[1] += g == p
            acc[2] += e
            acc[3] += len(g)

    def pack(a):
        return {"n": a[0], "exact": a[1], "exact_rate": a[1] / a[0],
                "edits": a[2], "chars": a[3], "char_acc": 1 - a[2] / a[3]}

    return pack(total), OrderedDict((k, pack(v)) for k, v in dom.items())


def main(argv=None):
    ap = argparse.ArgumentParser(description="给整句输入结果打分（整句全对、字正确率、分领域）")
    ap.add_argument("output", help="输出文件：每行一句，或每行 id<TAB>文字")
    ap.add_argument("--data", help="数据文件，默认用仓库里的 data/nova-eval.tsv")
    ap.add_argument("--strict", action="store_true", help="不做 他她它、的地得、其它 的归一化")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args(argv)
    data = a.data or default_data()
    if not data:
        sys.exit("错误：找不到数据文件，请用 --data 指定 nova-eval.tsv")
    rows = load_data(data)
    outputs, missing = load_output(a.output, rows)
    total, dom = score(rows, outputs, a.strict)
    if a.json:
        print(json.dumps({"strict": a.strict, "missing": missing, "all": total, "domains": dom},
                         ensure_ascii=False, indent=1))
        return
    print(f"句数 {total['n']}" + (f"（其中 {missing} 句没有输出，按空输出计分）" if missing else "")
          + ("，不归一化" if a.strict else ""))
    print(f"整句全对 {total['exact']}/{total['n']} = {100 * total['exact_rate']:.2f}%")
    print(f"字正确率 {100 * total['char_acc']:.2f}%（编辑距离和 {total['edits']} / 字数 {total['chars']}）")
    print()
    print(f"{'领域':<20}{'句数':>6}{'整句全对':>10}{'字正确率':>10}")
    for k, v in dom.items():
        print(f"{k:<22}{v['n']:>6}{100 * v['exact_rate']:>11.1f}%{100 * v['char_acc']:>11.2f}%")


if __name__ == "__main__":
    main()
