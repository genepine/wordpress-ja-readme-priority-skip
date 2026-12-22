#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
""".po / .pot から `#, gp-priority: low` フラグが付いたエントリーを洗い出す。

使い方:
  check_gp_priority.py path/to/ja.po          # 一覧を表示
  check_gp_priority.py path/to/ja.po --json   # JSON で出力

終了コード:
  0  gp-priority: low のエントリーなし(すべて通常どおり翻訳する)
  10 gp-priority: low のエントリーあり(該当エントリーの翻訳をスキップする)
  2  ファイルが読めない
"""
import argparse
import json
import re
import sys

PRIORITY_RE = re.compile(r"^gp-priority\s*:\s*([A-Za-z]+)$", re.IGNORECASE)


def unquote(s):
    s = s.strip()
    try:
        return json.loads(s)
    except ValueError:
        return s[1:-1] if len(s) >= 2 and s[0] == s[-1] == '"' else s


def parse_entries(lines):
    """PO を簡易パースし、obsolete を除いたエントリーのリストを返す。"""
    entries = []
    cur = None
    field = None

    def new():
        return {"flag_line": None, "flags": [], "msgctxt": [], "msgid": [],
                "msgstr": [], "obsolete": False, "started": False}

    def finish():
        nonlocal cur, field
        if cur is not None and (cur["started"] or cur["flags"]):
            entries.append(cur)
        cur, field = None, None

    for no, raw in enumerate(lines, 1):
        line = raw.rstrip("\r\n")
        if not line.strip():
            finish()
            continue
        if cur is None:
            cur = new()
        if line.startswith("#~"):
            cur["obsolete"] = True
            continue
        if line.startswith("#,"):
            if cur["started"]:  # 前のエントリーの直後に空行なしで次が始まった
                finish()
                cur = new()
            cur["flag_line"] = no
            cur["flags"] += [f.strip() for f in line[2:].split(",") if f.strip()]
            continue
        if line.startswith("#"):
            if cur["started"] and field == "msgstr":
                finish()
                cur = new()
            continue
        if line.startswith("msgctxt"):
            field = "msgctxt"
            cur["started"] = True
            cur["msgctxt"].append(unquote(line[len("msgctxt"):]))
        elif line.startswith("msgid_plural"):
            field = "plural"
        elif line.startswith("msgid"):
            field = "msgid"
            cur["started"] = True
            cur["msgid"].append(unquote(line[len("msgid"):]))
        elif line.startswith("msgstr"):
            field = "msgstr"
            cur["msgstr"].append(unquote(line.split(None, 1)[1] if " " in line else '""'))
        elif line.lstrip().startswith('"'):
            if field in ("msgctxt", "msgid", "msgstr"):
                cur[field].append(unquote(line))
    finish()
    return [e for e in entries if not e["obsolete"]]


def find_low(entries):
    found = []
    for e in entries:
        msgid = "".join(e["msgid"])
        if not msgid:  # ヘッダーエントリー
            continue
        values = [m.group(1).lower() for m in (PRIORITY_RE.match(f) for f in e["flags"]) if m]
        if "low" in values:
            found.append({
                "line": e["flag_line"],
                "msgctxt": "".join(e["msgctxt"]),
                "msgid": msgid,
                "translated": bool("".join(e["msgstr"]).strip()),
            })
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("po", help=".po / .pot ファイルのパス")
    ap.add_argument("--json", action="store_true", help="JSON で出力する")
    args = ap.parse_args()

    try:
        with open(args.po, encoding="utf-8-sig", errors="replace") as f:
            lines = f.readlines()
    except OSError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2

    found = find_low(parse_entries(lines))

    if args.json:
        print(json.dumps(found, ensure_ascii=False, indent=2))
    elif not found:
        print("gp-priority: low のエントリーなし: すべて通常どおり翻訳できます")
    else:
        done = sum(1 for x in found if x["translated"])
        print("gp-priority: low のエントリー: %d 件 (未翻訳 %d 件 / 翻訳済み %d 件)"
              % (len(found), len(found) - done, done))
        for x in found:
            text = x["msgid"].replace("\n", " ")
            if len(text) > 80:
                text = text[:80] + "…"
            print("L%s: %s (%s)" % (x["line"], text, "翻訳済み" if x["translated"] else "未翻訳"))
        print("SKIP: 上記のエントリーは翻訳対象から外してください")
    return 10 if found else 0


if __name__ == "__main__":
    sys.exit(main())
