# Editing the translation

You need the setup from the [README](../README.md#translate-it) once: `python tools/setup.py`.

1. **Find the line.** `python tools/compare.py "part of the English"` prints its id, the Japanese and our English.
   A line that says "stored as" has its text under that other id, because the same Japanese occurs more than once.
2. **Change it.** Dialogue is in `work/translation/en/scripts/*.en.json`, menus and descriptions in `work/translation/en/tables/*.en.json`.
   Search for the id. If it occurs in several files, change the one with `fix` in its name: those files win.
3. **Check it.** `python tools/insert.py` lists text that is missing, too long or has broken markup. An unchanged copy lists 62 short menu
   words that go past their nominal width on purpose. Your change should add none.
4. **Build and look.** `python tools/build.py` writes `work/output/test.iso`; `python tools/verify.py` checks its structure.

Pictures have their own files in `work/translation/en/`: `labels.json` (menu labels, narration), `tips.json` (loading tips), `caution.json`
and `credits.json`. After a change run `tools/labels.py`, `tools/tips.py` or `tools/panels.py`, then build.

## Rules

- A dialogue page holds 3 lines, about 145 characters in all. The tool wraps it. A choice holds about 36 characters, a popup 74.
- Keep `%s` and `%d`, in the same order. A name of up to 8 letters goes there.
- Keep `{r}...{/r}` (red words) around the matching English, the same number of times.
- Default names of Shinki have at most 8 letters, and the default gear set name at most 6. Longer ones make the game reject the save.
- Names and terms come from `work/glossary/glossary.json`, voices from `characters.json` and `style.md` there.
- Never guess a character's gender from the name.
- Do not commit Japanese script text. Names and terms are fine.

For another language, give every id its new text in these files. The font holds A-Z, digits and the accented letters listed as `CHARS` in
`tools/font.py`; add what your language needs there and to the ranges in `tools/vwf_build.py` and `tools/vwf`.
