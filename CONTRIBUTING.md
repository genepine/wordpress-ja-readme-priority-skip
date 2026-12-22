# コントリビューションガイド

`wordpress-ja-readme-priority-skip` への Issue・Pull Request を歓迎します。

## 歓迎する内容

- 判定ルールの誤りや、判定漏れ・誤判定の報告
- `.po` で見つかった別の書き方のフラグの報告
- `SKILL.md`、README、スクリプトの改善

## Issue で報告するとき

- 問題が起きた `.po` のエントリー(`#.` / `#,` / `msgid` / `msgstr` の行)
- 期待した判定と、実際の判定

## Pull Request の手順

1. このリポジトリを fork し、作業用ブランチを作る
2. 変更する。判定基準を変える場合は `SKILL.md`、`scripts/check_gp_priority.py`、README をそろえて更新する
3. 判定に関する変更には `tests/` にテストを追加する
4. `python -m unittest discover -s tests` が通ることを確認して Pull Request を作る

## ルール

- このSkillは「どのエントリーを翻訳しないか」の判定だけを担当します。表記ルールは `wordpress-ja-translation-guide`、指定訳語は `wordpress-ja-term-glossary` で扱います
- スクリプトは Python 標準ライブラリのみで動くようにします

## ライセンス

提供いただいた内容は [GPL-2.0-or-later](./LICENSE) で公開されます。
