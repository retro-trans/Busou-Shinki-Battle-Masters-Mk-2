# How the game stores text, and how this patch changes it

Source: NPJH50453 (Japan), 1,750,925,312 bytes, SHA-1 `28573dfb79a76d902c29576c585d9710861e21aa`. The source image is never written to.

## Formats
| What | Where | Tool |
|---|---|---|
| Archives (CRI CPK, CRILAYLA compression) | `PSP_GAME/USRDIR/*.CPK` | `tools/cpk.py`, `tools/crilayla.rs` |
| Bundles (`.bnd`) inside the archives | DATA.CPK | `tools/bnd.py` |
| Scripts (`.sqe`, compiled event code, UTF-8 strings) | `script/adv` in DATA / DATA2 | `tools/sqe.py` |
| Tables (`.bin`, UTF-8 pool with absolute offsets) and messages (`.json`) | bundles, AVATAR.CPK | `tools/tables.py` |
| Font (glyph sheet `himeFont.gim`, table `.fnt`) | DATA2.CPK | `tools/font.py` |
| Pictures (GIM) and menu models (GMO) | bundles, DATA.CPK `tipsbg/` | `tools/gim.py`, `tools/gmo.py`, `tools/images.py` |
| Shinki TV entry (title, description of the opening movie) | STV01.CPK `shinkitv/STV01.json`, text in `work/translation/en/shinkitv.json` | `tools/insert.py` |
| Program text | EBOOT.BIN, menu overlay | `tools/elf_text.py` |

A script page is one text reference per call; calls with a name (`%s`) take exactly one argument. Red words are character ranges stored as numbers next to the page and are recalculated.

## Program changes (`tools/patch_code.py`, `tools/vwf_build.py`)
- Variable-width font: a width table and a small routine; no change to memory layout, clock, threads or file access.
- Dialogue columns 80 -> 26 (in full-width cells) so the engine's own wrap still catches a line with a long player name.
- Colour reset at the start of a page covers 255 characters instead of 75.
- Menu labels: centring (0x088f23a0) and automatic line breaks (0x088f1cb0) measured text as number of characters x 15/14 of the size; they now use the width table and break at spaces. Lines without Latin letters give the same result as before. The two functions sit in the dead bodies of the replaced text setters (0x08915f60, 0x08916124).
- A script call without text adds no line to the page. The English text of a page with a name may sit in one call and leave the call before it empty (207 pages).
- Tips list (menu.elf 0x08a14fd0, 0x08a14fec): titles are cut after 29 characters instead of 13; the buffer (64) is unchanged.
- `DATA.CPK` and `AVATAR.CPK` are always read from the disc, also after the data install: the install files (`INSDIR/*.DNS`) are signed copies of the Japanese archives and cannot be replaced. Other installed archives (voices, music, event pictures) are used as before.

## Limits
- Dialogue page 3 lines of 356 px; choice 250 px; popups 74 characters; name plate about 118 px.
- Names (player, Shinki): 8 letters on the in-game keyboard; 24 bytes in the save. Default Shinki names are therefore at most 8 letters (`work/glossary/default_names.json`).
- The image must stay below 1.8 GB (UMD). `tools/package.py` stops if it does not.

## Real hardware
Text drawing, archives and code patches use only what the original does (same calls, same memory). Not tested on a PSP so far. Possible differences to watch: loading time of the archives, which are read from UMD even with the data install, and seek time for members that grew and moved to the end of the archive.
Saves are compatible in both directions as far as the format goes (UTF-8 names); names of Shinki bought before patching stay Japanese in the save.

## Commands
```
python tools/setup.py              unpack the source image into work/source, export the text, draw the English pictures (once)
python tools/compare.py TEXT       Japanese beside our English; --all writes everything to a file
python tools/batch.py make         work packets; check / pair / import: see the file header
python tools/insert.py             dry run: counts, missing texts, texts that do not fit
python tools/build.py              work/output/test.iso
python tools/verify.py             structural check of the rebuilt scripts and bundles
python tools/isochk.py             every file of the image compared with the source
python tools/package.py 0.1.2      xdelta patch, applied once and compared
python tools/strip_jp.py           git-safe copies of the translation
```
Pictures: `tools/labels.py` (menu labels, narration), `tools/tips.py` (loading tips), `tools/panels.py` (caution screen, staff roll).

## Debugging
`python tools/emu.py start work/output/test.iso` starts a muted, windowless PPSSPP on port 46310 that only this project uses. `tools/play.py` reads the current page from memory and drives the game by its text (`newgame`, `text`, `talk N out.png`); `tools/walk.py` sends a list of keys and collects screenshots; `tools/dbg.py` saves and loads states and reads memory. Page text in memory can be searched in `work/source/units/scripts.json` to find its record id.

## Archive rules the game depends on

- A member that the original stores uncompressed (`ui/title.bnd`, `ui/placeselect.bnd`, sound banks) must stay uncompressed. A compressed `title.bnd` boots, but the first loading screen of a new game never ends.
- Tables (`.bin`) and message files (`.json`) keep their exact original size: new strings reuse the room of the old ones, JSON is padded with spaces. Files behind them in a bundle therefore do not move.

## Page breaks in tables
Rail Action descriptions (`railactionlist*.bin`) and two rival cards hold form feeds (0x0C). In the item panel each form feed starts a new page (L/R), 4 lines of 240 px per page; text without them is cut after 4 lines. `textlib.pages()` wraps the English and sets them; in the rival cards they separate the profiles and are kept from the translation.

## Limits found in the playtest of 0.1.1
- Loading a save checks (menu.elf 0x089b2d6c-0x089b2f4c, again at 0x089b2f78) that the player name, every Shinki name and every used gear set name has fewer than 9 letters; otherwise the whole save counts as corrupted. An unnamed gear set gets the default name plus two digits, so that default may have at most 6 letters (`mi_shinkieditmessage.json#31b`, asserted in tools/insert.py).
- Speaker plate: 10 columns of 14 px, x -11 (menu.elf 0x08ae090c, 0x08ae0ae4).
- The item panel pads the class name to 8 letters: longer names carry their own two spaces (z_zclass_fix.json).
- Labels on the F Battle class page have about 60 px.
- The quotation marks around Shinki names are constants in the EBOOT (file offsets 0x18b4b0, 0x18b4b4), used only by menu.elf.
