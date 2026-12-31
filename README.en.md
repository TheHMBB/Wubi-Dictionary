# Wubi Dictionary

[简体中文](README.md) | [繁體中文](README.zh-TW.md) | English

A maintained Wubi phrase dictionary — maintained by the Pinyin community.

Wubi users keep dwindling, and almost nobody maintains a Wubi dictionary the way Pinyin dictionaries are maintained; new words have to be accumulated one by one. This project takes a different approach: **borrow the continuously updated entries and frequencies from Rime Frost Pinyin ([gaboolic/rime-frost](https://github.com/gaboolic/rime-frost)) and generate a Wubi phrase table automatically** using the 86 Wubi phrase-coding rules. GitHub Actions syncs upstream, regenerates, and publishes a new version every three days.

## Contents

`wubi86_frost.dict.yaml`: about 30,000 high-frequency phrases of 2–4 characters, all missing from the common Wubi table (rime-wubi86 merged with Jidian Wubi).

Generation rules:

- Entries and frequencies come from Rime Frost `cn_dicts/base` + `cn_dicts/ext`; the top 30,000 by frequency are kept;
- Sentence-segmentation collocation fragments (e.g. 「的时候」, 「是不是」) are filtered out;
- Codes follow the 86 Wubi phrase rules: for 2-character words, the first two code letters of each character; for 3-character words, the first letter of the first two characters plus the first two of the last; for 4-character words, the first letter of characters 1, 2, 3 and the last;
- Weights are compressed below existing phrases so new words never steal the first-candidate slot; after you actually type them a few times, Rime's user-dictionary learning promotes them automatically.

## Installation

Works with Weasel, Trime, and other Rime frontends, assuming your Wubi schema's dictionary is named `wubi86`:

1. Download `wubi86_frost.dict.yaml` (repository root, or the zip in Releases) into your Rime user directory;
2. Add to the header of `wubi86.dict.yaml` (between `---` and `...`):

   ```yaml
   import_tables:
     - wubi86_frost
   ```

3. Redeploy.

Rollback: delete `wubi86_frost.dict.yaml`, remove `import_tables` from the main table, and redeploy. Your learning records (userdb) are untouched.

Try a few new words to verify: `watc` 人工智能 (artificial intelligence), `ukxg` 产品经理 (product manager), `qtmy` 银行账户 (bank account), `gygc` 开放平台 (open platform), `caju` 通勤时间 (commute time). About half of the new words share codes with existing entries and carry lower weights, so they may not be the first candidate — that is by design.

## Hands-free updates (Windows)

`tools/update-wubi-dict.ps1` silently checks for and applies dictionary updates at logon: it compares the dictionary file version on GitHub, and only when changed downloads, validates, backs up the old file, replaces it, and redeploys via `WeaselDeployer.exe /deploy`. With no update or on any error it writes one log line (`wubi-dict-updater.log` in the Rime directory) and exits. Put the script anywhere and create a logon-triggered, hidden Task Scheduler task for it.

## Hands-free updates (Android)

On Android, the author's [Trime fork](https://github.com/TheHMBB/trime/releases/latest) has built-in dictionary auto-update: once enabled, it updates the bundled dictionaries — the Wubi supplement and the Rime Frost pinyin dictionaries (`pinyin/`) — on a schedule via a signed manifest (`manifest.json`, signature verification mandatory), scoped to the schemas you have enabled, with no manual file copying. You can also add any https `.dict.yaml` URL to update other dictionaries. The feature is off by default and the code is open source for auditing; the stable release is out, and the link above always points to the latest stable release, which is the default download. The fork also adds image clipboard, screenshot prompts, and other touches familiar from mainstream keyboards.

Note: the fork is signed differently from official Trime and cannot install over it. Back up your Rime user directory first, uninstall the official build, then install the fork.

## Update mechanism

GitHub Actions runs every three days (manual dispatch also available): pull the latest Rime Frost dictionaries → regenerate → compare with the previous version → only commit and publish a Release when something changed, with added/removed counts and examples of new words in the notes. The upstream commit behind the current version is recorded in `.upstream-commit`. Each update also produces a signed manifest, `manifest.json` (hashes and versions of every dictionary file), with its signature `manifest.json.sig`, which the Trime fork verifies during dictionary auto-update.

## Repository layout

- `wubi86_frost.dict.yaml` — the generated Wubi phrase supplement
- `pinyin/` — Rime Frost pinyin dictionaries (distributed via the signed manifest)
- `manifest.json` / `manifest.json.sig` — signed manifest and signature, the verification basis for dictionary auto-update
- `scripts/build_wubi_frost.py` — conversion script (filter rules, size limit, weight mapping)
- `data/char_codes.tsv` — primary 86 Wubi code for 70,981 single characters
- `data/existing_words.txt` — words already in the existing Wubi table, excluded during generation
- `.github/workflows/update.yml` — the every-three-days update pipeline

## License and credits

Released under GPL-3.0. Entries and frequencies come from Rime Frost [gaboolic/rime-frost](https://github.com/gaboolic/rime-frost) (GPL-3.0, itself derived from Rime Ice [iDvel/rime-ice](https://github.com/iDvel/rime-ice)); single-character codes come from a merged rime-wubi86 + Jidian Wubi ([KyleBing/rime-wubi86-jidian](https://github.com/KyleBing/rime-wubi86-jidian), MIT) table.

Found a wrong code, or want a larger table or different filter rules? Issues are welcome.
