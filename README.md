# wordpress-ja-readme-priority-skip

日本語 | [English](./README.en.md)

WordPress プラグイン・テーマの `.po` ファイルを日本語に翻訳する際に、`#, gp-priority: low` フラグが付いたエントリーを**翻訳せずにスキップする** [Claude Skill](https://www.anthropic.com/news/skills) です。
特にReadmeの更新履歴に付加されているものが対象です(割合が多いため)。

[translate.wordpress.org](https://translate.wordpress.org/) から Export した readme の `.po`(Stable Readme)では、changelog の項目などに次のようなフラグが付いています。これらは優先度が低いため、翻訳対象から外します。

```
#. Found in changelog list item.
#, gp-priority: low
msgid "TWEAK: Updated some affected code fragments to satisfy the WordPress.Security.NonceVerification.Recommended PHPCS rule."
msgstr ""
```

[`wordpress-ja-translation-guide`](https://github.com/rocket-martue/wordpress-ja-translation-guide/) の追加スキルとして作られており、「どのエントリーを翻訳しないか」の判定だけを担当します。翻訳に進むエントリーの表記・訳語ルールは `wordpress-ja-translation-guide` に従います。

## このSkillがやること

- `.po` の翻訳・レビュー・翻訳提案の依頼を受けたとき、訳文を作る前に `gp-priority: low` が付いたエントリーを洗い出す
- 該当エントリーは翻訳・下訳・`.po` への書き込みを行わず、`msgstr ""` のまま残す(すでに訳文があるものは変更しない)
- フラグのないエントリーは、通常どおり `wordpress-ja-translation-guide` の手順で翻訳する
- バッチ翻訳では該当エントリーをバッチから除外し、「残りが `gp-priority: low` だけなら完了」として扱う
- 作業の最後に、スキップした件数を報告する

### 判定基準

- 対象は、フラグ行(`#,` で始まる行)に `gp-priority: low` があるエントリー。大文字小文字は区別せず、`:` の前後の空白は無視する
- 他のフラグとの併記も対象(`#, php-format, gp-priority: low` / `#, gp-priority: low, php-format`)
- `gp-priority: high` など low 以外の値は対象外(通常どおり翻訳する)
- obsolete エントリー(`#~`)とヘッダーエントリー(`msgid ""`)は対象外
- msgid が複数行に分かれているエントリーも、1つのエントリーとして扱う
- ユーザーが「low のものも翻訳して」と明示した場合は、その指示を優先する(最初に一度だけその旨を伝えてから翻訳する)
- readme.txt の本文だけが渡された場合は、フラグが `.po` にしか付かないため判定できない。ユーザーに `.po` の Export を依頼するか、スキップ対象があるかを確認する

詳細は [`SKILL.md`](./SKILL.md) を参照してください。

## 使い方

### Claude Code / Claude.ai (Desktop, Cowork)

1. このリポジトリをダウンロードまたは `git clone` する
2. `wordpress-ja-readme-priority-skip/` フォルダを Skills ディレクトリに配置する、または `.skill` ファイルとしてインストールする
3. `wordpress-ja-translation-guide` も同じ環境にインストールしておく
4. `.po` の翻訳を依頼すると、翻訳に入る前にこのSkillが参照されます

### .skillファイルとして直接共有する場合

このリポジトリの [Releases](../../releases)(または直接配布されたファイル)から `wordpress-ja-readme-priority-skip.skill` を入手し、Claude にインストールしてください。

### スクリプトを単体で使う

判定には標準ライブラリだけで動く [`scripts/check_gp_priority.py`](./scripts/check_gp_priority.py) を使います。

```bash
python scripts/check_gp_priority.py path/to/ja.po          # 一覧を表示
python scripts/check_gp_priority.py path/to/ja.po --json   # JSON で出力(バッチからの除外に使う)
```

```
gp-priority: low のエントリー: 2 件 (未翻訳 2 件 / 翻訳済み 0 件)
L6: TWEAK: Updated some affected code fragments to satisfy the WordPress.Security.No… (未翻訳)
L11: FIX: Delayed plugin updates now stay in the list when the WordPress updates cron… (未翻訳)
SKIP: 上記のエントリーは翻訳対象から外してください
```

行番号は `#, gp-priority: low` のフラグ行です。`--json` は `line` / `msgctxt` / `msgid` / `translated` を持つ配列を出力します。

| 終了コード | 意味 |
|---|---|
| `0` | `gp-priority: low` のエントリーなし(すべて通常どおり翻訳する) |
| `10` | 該当エントリーあり(該当エントリーの翻訳をスキップする) |
| `2` | ファイルが読めないなどのエラー |

## 注意事項

- このSkillは `.po` のフラグだけを見ます。`apply_translations.py` の `--list` や `po_chunk.py` は `gp-priority: low` を区別しないため、該当エントリーが未翻訳として一覧に出ます。`check_gp_priority.py --json` の msgid と照合して除外してください
- スキップしたエントリーは未翻訳のまま残るため、translate.wordpress.org 上では未翻訳として表示され続けます
- このSkillはスキップの判定だけを行います。翻訳に進んだエントリーの訳文はドラフトであり、`translate.wordpress.org` への反映は、必ず人間によるレビューを経てから行ってください

## 開発者向け: .skillファイルの生成方法

`.skill`ファイルはビルド成果物のため、このリポジトリにはコミットされていません(`.gitignore`で除外)。配布用の`.skill`は、`vX.Y.Z` 形式のタグをpushすると GitHub Actions(`.github/workflows/release.yml`)がテストを実行したうえでビルドし、[Releases](../../releases)に自動で添付します。以下のスクリプトは、手元で内容を確認したいときに使ってください。

### 必要なもの

- Python 3.8以降(標準ライブラリのみで動作、追加インストール不要)

### 生成コマンド

```bash
python scripts/package_skill.py
```

`dist/wordpress-ja-readme-priority-skip.skill` が生成されます。出力先を変えたい場合は `-o` オプションで指定できます。

```bash
python scripts/package_skill.py -o dist
```

### スクリプトがやっていること

- `SKILL.md` の存在と、frontmatter(`name` / `description`)が正しく書かれているかを検証
- `.git` / `.github` / `dist` / `__pycache__` / `tests` / `CLAUDE.md` / `package_skill.py` など配布に不要なファイルを除外しつつ、リポジトリ全体を `wordpress-ja-readme-priority-skip/` フォルダごとzip化(`scripts/check_gp_priority.py` は SKILL.md が参照するランタイムツールのため同梱)

### リリース手順

```bash
git tag v1.0.0
git push origin v1.0.0
```

### テスト

```bash
python -m unittest discover -s tests
```

`tests/` は標準ライブラリの unittest だけで動きます。`scripts/check_gp_priority.py` を変更したら通してください。実際の `.po` の例(changelog 項目のフラグ)や、フラグの併記・複数行 msgid・obsolete などの回帰テストを含みます。

## 貢献

判定ルールの誤りや、`.po` で見つかった別の書き方のフラグがあれば、[`CONTRIBUTING.md`](./CONTRIBUTING.md) を参照のうえ、Issue・Pull Requestを歓迎します。

## ライセンス

[GPL-2.0-or-later](./LICENSE)
