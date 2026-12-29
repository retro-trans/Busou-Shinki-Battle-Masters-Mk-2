# Coverage of build 0.8.0

## Translation (every record in the inventory)
| Text | Records | Missing |
|---|---|---|
| Dialogue and narration pages | 18,197 | 0 |
| Choices | 948 | 0 |
| Event popups | 31 | 0 |
| Tables and messages (all occurrences) | 15,391 | 0 |
| Shinki TV entry | 1 title, 1 description | 0 |
| Loading tips (pictures) | 124 | 0 |
| Menu label pictures, narration, caution screen, staff roll | see `work/ui` | 0 |

Kept on purpose: speech, opening movie, title logo, comments and developer names inside data files that the game never shows (`avatar/railactions/*.bnd`, `ai/status.json`), and the original's own mistakes in speaker plates (listed in REVIEW_NOTES.md).

Review: accuracy pass on all dialogue; editorial and proofreading pass on all dialogue (batches s00-s31). Tables were read once by the translator, checked by tools and sampled in review; they had no separate editorial pass.

## Playtest (PPSSPP, muted; no real PSP)
Played on 0.1.0 and 0.1.1. 0.8.0 holds the same text and got a short check: boot, load a save, menus, item panel.

| Seen in this build line | State |
|---|---|
| Boot, title, new game, narration, registration, name entry | OK |
| Save, load on a newer build, data install | OK |
| Shop: buy Shinki, buy / sell parts menus, item panel, tutorial list and first tutorial | OK |
| World map, area menus | OK |
| Home: news, Shinki data, gear editor, records, titles, gear catalog, friend cards, tips, Shinki TV, options, event log | OK (friend cards and gear catalog still empty in the test save) |
| Arcade: rival list, gear list, match setup, versus screen, battle, pause, defeat, rematch, win, prizes, dialogue before and after | OK, more than 20 matches (opponent's LP lowered by a test tool) |
| Gear editor: equipment list, gear sets, Rail Action list and all pages of a Rail Action description | OK |
| Shinki Center: tournament list, regulation messages, defeat; Arnval Queen (type limit lifted in memory, 0.1.0) | OK |
| F3 Qualifier 1, Howling Queen, Kemotech Cup, Tag Match G1 | OK, cleared with the normal entry rules (opponents' LP lowered) |
| Premium Shop, Training, F Battle Arena introduction and F1 / F2 / F3 pages | OK |
| Rename and recolour a Shinki; name, save and load gear sets; save and load with 8-letter names | OK |
| First Ianeira and first Howling home event, event log entry | OK |
| Wireless battle | menus only: the emulator stays at "Connecting to network...", in the original game too |
| Details | full report and screenshots are kept locally, not in this repository |
| Not reached | F Class tournaments, a wireless match, all later events and the ending, staff roll in motion |
