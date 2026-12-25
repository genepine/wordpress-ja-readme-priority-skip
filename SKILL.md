---
name: "wordpress-ja-readme-priority-skip"
description: '.po / .pot 内のエントリーに `#, gp-priority: low` フラグが付いている場合、そのエントリーを翻訳せずにスキップする事前チェック用Skill。translate.wordpress.org から Export した readme(-readme プロジェクト)の .po には、changelog の項目などに `#, gp-priority: low` が付いており、これらは優先度が低く翻訳対象外とする。WordPress プラグイン/テーマの .po ファイルや readme の文字列を日本語に翻訳・レビュー・翻訳提案する前に必ずこのSkillで該当エントリーを洗い出し、wordpress-ja-translation-guide より先に参照すること。「.po を翻訳して」「readme を日本語に訳して」「-readme プロジェクトを翻訳したい」「changelog の項目も訳して」といった依頼が対象。'
---

# gp-priority: low エントリーの翻訳スキップ Skill

`.po` のエントリーに次のように `gp-priority: low` フラグが付いているものは、**翻訳しない**(`msgstr ""` のまま残す)。

```
#. Found in changelog list item.
#, gp-priority: low
msgid "TWEAK: Updated some affected code fragments to satisfy the WordPress.Security.NonceVerification.Recommended PHPCS rule."
msgstr ""
```

スキップ単位は**エントリー単位**。同じ `.po` の中でフラグのないエントリーは、通常どおり翻訳する。
翻訳に進むエントリーの表記・訳語ルールは `wordpress-ja-translation-guide` に従う。このSkillは「どのエントリーを翻訳しないか」の判定だけを担当する。

## 判定の手順

`.po` / `.pot` を翻訳・レビューする依頼を受けたら、訳文を作る前に次を行う。

1. `scripts/check_gp_priority.py` で、対象ファイルのスキップ対象エントリーを洗い出す(フルパスで呼ぶ。Skill と同じディレクトリ配下の `scripts/` にある。Claude Code の標準配置なら `~/.claude/skills/wordpress-ja-readme-priority-skip/scripts/check_gp_priority.py`)

   ```
   python3 check_gp_priority.py path/to/ja.po          # 一覧を表示
   python3 check_gp_priority.py path/to/ja.po --json   # msgid の一覧を JSON で出力
   ```

   - 終了コード `0` = `gp-priority: low` のエントリーなし → すべて通常どおり翻訳する
   - 終了コード `10` = 該当エントリーあり → 一覧のエントリーを翻訳対象から外す
   - 終了コード `2` = ファイルが読めないなどのエラー → ユーザーに報告して確認する
2. スクリプトが使えない環境では、`.po` から `#,` で始まるフラグ行に `gp-priority: low` を含むエントリーを自分で探し、同じ基準で判定する

## 判定基準

- 対象は、フラグ行(`#,` で始まる行)に `gp-priority: low` があるエントリー。大文字小文字は区別せず、`:` の前後の空白は無視する
- 他のフラグとの併記も対象(`#, php-format, gp-priority: low` / `#, gp-priority: low, php-format`)
- `gp-priority: high` など low 以外の値は対象外(通常どおり翻訳する)
- obsolete エントリー(`#~` で始まる行)と、ヘッダーエントリー(`msgid ""`)は対象外
- msgid が複数行に分かれているエントリーも、1つのエントリーとして扱う

## スキップ時の振る舞い

- 該当エントリーの翻訳、下訳、`.po` への書き込みを**行わない**。レビュー依頼の場合もレビュー対象にしない
- すでに訳文が入っている該当エントリーは、変更せずそのまま残す
- バッチ翻訳で `po_chunk.py` を使う場合は `--skip-low` を付けて除外する。`apply_translations.py` の `--list` は区別しないため、`check_gp_priority.py --json` の msgid 一覧と照合して**バッチから除外**する。スキップ対象を JSON に入れて書き込まない
- 該当エントリーは未翻訳のまま残るため、「未翻訳が 0 件になる」ことを完了条件にしない。**残りが `gp-priority: low` のエントリーだけなら完了**として扱う
- 作業の最後に「`gp-priority: low` のため N 件をスキップしました」と件数を報告する。ユーザーが求めたときは、該当エントリーの一覧(行番号と msgid)を示す

## ユーザーが明示的に翻訳を求めた場合

ユーザーが「low のものも翻訳して」などと明示的に指示した場合は、その指示を優先して翻訳に進んでよい。ただし最初に一度だけ「`gp-priority: low` のエントリーですが、指示に従って翻訳します」と明示してから進める。

## .po が手元にない場合

readme.txt の本文だけを渡された場合は、`gp-priority` の有無を判定できない(フラグは translate.wordpress.org から Export した `.po` に付くもの)。その場合は勝手に判断せず、translate.wordpress.org の「Stable Readme」から `.po` を Export して渡してもらうか、スキップ対象があるかをユーザーに確認する。

## 通常翻訳に進む場合

判定が「該当エントリーなし」、または該当を除いた残りのエントリーは、`wordpress-ja-translation-guide`(必要に応じて `wordpress-ja-term-glossary`)の手順に従って翻訳する。
