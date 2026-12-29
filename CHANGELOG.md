# Changelog

## 0.8.0 - 2026-12-29 (first public release)
- Numbered 0.8.0 for the public release. It was first published for a short time as 0.1.2; the English image is identical.
- No change to the text. Menu and table strings are now stored in a fixed order, so building from the same source always gives the same image.
- `tools/setup.py` unpacks the game and draws the English pictures; `tools/compare.py` shows the Japanese beside the English.
- Fixed the first build in a fresh copy of the project, which failed while compiling the compressor.

## 0.1.1 - 2026-12-28 (not released)
Replaces 0.1.0, which should not be used.
- Fixed: saving a gear set without typing a name made the whole save unloadable ("Loading failed. The save data is corrupted."). The default name is now "NoName". A save already damaged by 0.1.0 is still refused.
- Fixed: long speaker names no longer wrap in the name plate.
- Fixed: missing gap after "Rear Parts" and "Accessory" in the item panel.
- Fixed: labels that ran into their values on the F Battle class page, and into the arrow in the sell box.
- Fixed: Japanese brackets around Shinki names in Battle Record and Edit Battle Lines.
- Fixed: doubled quotation marks in the Shinki TV question.
- Text: no space after an ellipsis that opens a page; "N-no" in two event log entries.

## 0.1.0 - 2026-12-28 (first build, not released)
Translation
- All story, event and battle dialogue, choices and popups in English.
- Menus, help, system and error messages, Shinki, gear and Rail Action names and descriptions, rival profiles, tournaments, news, tips, tutorials, event log, titles, staff roll and the Shinki TV entry.
- Text inside pictures: menu labels, narration, loading tips, caution screen.

Program
- Variable-width font; line breaks, centring and red key words follow the real text width.
- Long player names wrap instead of running out of the window.
- Titles in the tips list are cut after 29 characters instead of 13.
- Rail Action descriptions are split into pages of 4 lines, as in the original.
- Names inside a dialogue page no longer leave an empty first line.
- `DATA.CPK` and `AVATAR.CPK` are always read from the disc, so the game stays English after a data install.

Known limits
- Tested in an emulator only (PPSSPP), not on a real PSP.
- Tournaments beyond the first ones, later events, the ending and wireless matches have not been played yet (see docs/COVERAGE.md).
- Speech, the opening movie and the logo keep their Japanese.
- Names of Shinki in a save made with the Japanese version stay as saved.
