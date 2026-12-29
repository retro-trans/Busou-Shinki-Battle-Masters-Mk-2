# Busou Shinki: Battle Masters Mk. 2 — translation project

An English translation of **Busou Shinki: Battle Masters Mk. 2** (PSP, Konami, 2011), and the tools it is built with.
It supports the Japanese edition **NPJH50453**.

## Contribute

All the text we found is translated, but no human has proofread it yet, and only the early part of the game has been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status). A test on a real PSP would help a lot.

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Busou-Shinki-Battle-Masters-Mk-2/releases/tag/v0.8.0)**, the first public patch. All the text we found is in English, but only the early part
of the game has been played, so please expect some rough spots and report them.

It covers:

- All story, event and battle dialogue: 18,197 pages, 948 choices and 31 popups.
- 15,391 menu and table strings: gear, Rail Actions, Shinki, rivals, tournaments, news, tips, titles and messages.
- Text in pictures: menu labels, narration, loading tips, caution screen and staff roll.
- A proportional English font.

The voices, the opening movie and the logo stay in Japanese.

### Apply

Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), click **Refresh catalog**, choose **Automatic**, select
your game image and choose **Latest**. To patch by hand, use Delta Patcher or xdelta3 with the file below.

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PSP | Japan (NPJH50453) | Japanese ISO | [Busou-Shinki-Battle-Masters-Mk-2-English-v0.8.0.xdelta](https://github.com/retro-trans/Busou-Shinki-Battle-Masters-Mk-2/releases/download/v0.8.0/Busou-Shinki-Battle-Masters-Mk-2-English-v0.8.0.xdelta) |

Your ISO must match these values:

| | |
| --- | --- |
| Size | 1,750,925,312 bytes |
| SHA-1 | `28573dfb79a76d902c29576c585d9710861e21aa` |
| MD5 | `3e0ba4287a2d3e909bfe6699b3fab686` |

With xdelta3 on the command line:

    xdelta3 -d -s "Busou Shinki - Battle Masters Mk. 2 (Japan) [PSP].iso" Busou-Shinki-Battle-Masters-Mk-2-English-v0.8.0.xdelta "Busou Shinki - Battle Masters Mk. 2 (English v0.8.0).iso"

The result must have the SHA-1 `c6c7aa6663cc1e4fc3d2075505a5dddeb65b8318`.

**Start the patched game from a cold boot and load an ordinary save.** Emulator save states from another version keep the old program in memory.
Saves from the Japanese version use the same format but have not been tested. Shinki bought in the Japanese version keep their Japanese names.

## Check the translation

After the setup [below](#translate-it), this shows the Japanese beside our English, from your own copy of the game:

```sh
python tools/compare.py "burning souls"   # search in either language, or by line id
python tools/compare.py --all             # everything, into work/source/compare.txt
```

## Translate it

To fix a line, or to take the game into another language, start with **[docs/EDITING.md](docs/EDITING.md)**.

1. Put your ISO in this folder, named `Busou Shinki - Battle Masters Mk. 2 (Japan) [PSP].iso`.
2. Get the decrypted program from PPSSPP. Set `DumpFileTypes = 1` in the `[General]` section of `ppsspp.ini`, start the game once, and copy
   `PSP/SYSTEM/DUMP/NPJH50453_EBOOT.BIN` to `work/source/eboot/EBOOT.dec.bin`.
3. Run:

```sh
python tools/setup.py      # unpack your ISO, export the text, draw the English pictures (once, about a minute)
#   edit work/translation/en/scripts/*.en.json and tables/*.en.json
python tools/insert.py     # lists text that is missing or does not fit
python tools/build.py      # builds work/output/test.iso
python tools/verify.py     # checks the rebuilt files
python tools/isochk.py     # compares every file of the image with the original
```

Without any changes this rebuilds the exact 0.8.0 image above.

## What is here

| Path | Contents |
| --- | --- |
| [docs/EDITING.md](docs/EDITING.md) | **start here**: how to find, change and check a line |
| [docs/TECHNICAL.md](docs/TECHNICAL.md) | how the game stores its text, what the patch changes, every command |
| [docs/COVERAGE.md](docs/COVERAGE.md) | what is translated and what has been played |
| [docs/REVIEW_NOTES.md](docs/REVIEW_NOTES.md) | decisions made during review |
| [docs/TRANSLATOR_BRIEF.md](docs/TRANSLATOR_BRIEF.md), [docs/REVIEW_BRIEF.md](docs/REVIEW_BRIEF.md) | the instructions the machine passes worked from |
| [tools/](tools) | unpacking, build, checks, patch and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation |
| [work/glossary/](work/glossary) | names, terms, character voices and style |
| [work/ui/](work/ui) | labelled pictures and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

They are made and tested on Windows 11. You need:

- Python 3.8 or newer with `pip install numpy pillow pycdlib` (and `capstone` for `tools/mips.py`)
- [Rust](https://rustup.rs) with `rustup component add rust-src`, for the text engine and the compressor
- the Noto Sans JP variable font as `C:/Windows/Fonts/NotoSansJP-VF.ttf`

The tools read your ISO and never change it. `tools/package.py` makes the xdelta patch and needs
[retro-trans-tools](https://github.com/retro-trans/retro-trans-tools) in a folder next to this one. The playtest tools (`emu.py`, `play.py`,
`walk.py`, `dbg.py`) need a PPSSPP copy in `work/emulator`; you do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by Konami Digital Entertainment. This repository has no disc image and no Japanese
script. You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

The English letters are drawn from [Noto Sans JP](docs/noto-sans-jp-font-license.md), under the SIL Open Font License 1.1.

## Status

| | |
| --- | --- |
| Translation | 18,197 of 18,197 dialogue pages, 948 of 948 choices, 15,391 of 15,391 menu and table strings, all text found in pictures |
| Human proofreading | not started. The dialogue has had machine passes for accuracy, editing and proofreading; menus and tables were checked by tools and sampled |
| Playtesting | partial, in PPSSPP only |

**Played in English:** the opening, all Home menus, the shops, training, the arcade, F3 Qualifier 1, Howling Queen, Kemotech Cup, Tag Match G1,
and the first home events of Ianeira and Howling. The opponents' health was lowered with a test tool, so difficulty was not tested.

**Not played yet:** the F Battle tournaments after F3 Qualifier 1, later events, the ending, the moving staff roll, wireless and Friend Card battles, and
anything on a real PSP.

[CHANGELOG.md](CHANGELOG.md) lists every version.
