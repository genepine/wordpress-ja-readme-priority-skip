# wordpress-ja-readme-priority-skip

[日本語](./README.md) | English

A [Claude Skill](https://www.anthropic.com/news/skills) that **skips entries flagged `#, gp-priority: low`** when translating WordPress plugin or theme `.po` files into Japanese.

In the `.po` exported from [translate.wordpress.org](https://translate.wordpress.org/) for a readme (Stable Readme), items such as changelog entries carry a flag like this. They have low priority, so they are left out of the translation:

```
#. Found in changelog list item.
#, gp-priority: low
msgid "TWEAK: Updated some affected code fragments to satisfy the WordPress.Security.NonceVerification.Recommended PHPCS rule."
msgstr ""
```

It is an add-on for [`wordpress-ja-translation-guide`](https://github.com/rocket-martue/wordpress-ja-translation-guide/) and only decides which entries not to translate. The remaining entries follow the notation and word-choice rules of `wordpress-ja-translation-guide`.

> [!NOTE]
> This English README is a summary. The Skill itself (`SKILL.md`) is written in Japanese. For script options and developer details, see the [Japanese README](./README.md).

## What this Skill does

- When asked to translate, review, or propose translations for a `.po` file, it first finds the entries flagged `gp-priority: low`
- Those entries are not translated, drafted, or written to the `.po` file. They stay as `msgstr ""` (entries that already have a translation are left unchanged)
- Entries without the flag are translated as usual with the `wordpress-ja-translation-guide` workflow
- In batch translation, the flagged entries are excluded from the batches, and the job counts as done when only `gp-priority: low` entries remain
- At the end it reports how many entries were skipped

### Detection rules

- An entry counts when its flag line (starting with `#,`) contains `gp-priority: low`, case-insensitive, with spaces around `:` ignored
- Combined flags also count (`#, php-format, gp-priority: low`, `#, gp-priority: low, php-format`)
- Other values such as `gp-priority: high` are ignored (the entry is translated as usual)
- Obsolete entries (`#~`) and the header entry (`msgid ""`) are ignored
- A `msgid` split over several lines is treated as one entry
- If the user explicitly asks to translate the low-priority entries too, the user's instruction wins (it says so once, then translates)
- If only the text of a readme.txt is provided, the flag cannot be detected because it exists only in the exported `.po`; it asks for the `.po` or asks the user

## Usage

### Claude Code / Claude.ai (Desktop, Cowork)

1. Download or `git clone` this repository
2. Put the `wordpress-ja-readme-priority-skip/` folder in your Skills directory, or install it as a `.skill` file
3. Install `wordpress-ja-translation-guide` in the same environment
4. Ask Claude to translate a `.po` file, and this Skill is consulted before translation starts

### Installing from a .skill file

Get `wordpress-ja-readme-priority-skip.skill` from the [Releases](../../releases) page of this repository (or from a file shared with you) and install it in Claude.

### Using the script on its own

```bash
python scripts/check_gp_priority.py path/to/ja.po          # print the list
python scripts/check_gp_priority.py path/to/ja.po --json   # JSON output (for excluding entries from batches)
```

The reported line number is the flag line. `--json` outputs an array of `line` / `msgctxt` / `msgid` / `translated`.

| Exit code | Meaning |
|---|---|
| `0` | No `gp-priority: low` entries (translate everything as usual) |
| `10` | Flagged entries found (skip translating them) |
| `2` | Error, such as an unreadable file |

## Notes

- `apply_translations.py --list` and `po_chunk.py` in `wordpress-ja-translation-guide` do not distinguish `gp-priority: low`, so flagged entries show up as untranslated. Match them against the msgids from `check_gp_priority.py --json` and exclude them
- Skipped entries stay untranslated, so they keep showing as untranslated on translate.wordpress.org
- This Skill only decides what to skip. Translations of the remaining entries are **drafts**, and a human must review them before they go to translate.wordpress.org

## For developers

The scripts need Python 3.8 or later and use only the standard library.

| Script | Purpose |
|---|---|
| `check_gp_priority.py` | Lists entries flagged `gp-priority: low` in a `.po` / `.pot` file (runtime tool shipped in the `.skill`) |
| `package_skill.py` | Builds `dist/wordpress-ja-readme-priority-skip.skill` locally for inspection |

Release `.skill` files are built by GitHub Actions (`.github/workflows/release.yml`) from the contents of a `vX.Y.Z` tag, after the tests pass, and attached to [Releases](../../releases) automatically. Run the tests with `python -m unittest discover -s tests`.

## Contributing

Issues and pull requests are welcome if you find a mistake in the rules or a differently written flag in a `.po` file. See [`CONTRIBUTING.md`](./CONTRIBUTING.md) (in Japanese).

## License

[GPL-2.0-or-later](./LICENSE)
