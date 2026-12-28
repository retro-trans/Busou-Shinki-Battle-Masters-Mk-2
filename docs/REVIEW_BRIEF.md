# Brief for review agents
Read `BASE_RULES.md`, `docs/TRANSLATOR_BRIEF.md` (rules 1-9), `work/glossary/style.md`, the entries of `work/glossary/characters.json` for the speakers in your batch, and `docs/REVIEW_NOTES.md`. You did not write the translation: judge it fresh.

Sheet: run `python tools/batch.py pair sNN`; it writes `work/source/review/sNN.txt`: each numbered Japanese row, and under it `    > ` the current English. Rows starting with `=` are repeats (context). Read it with the Read tool in order, slice by slice (80 rows), every row.

## Pass r1: accuracy
Compare every row with the Japanese. Look for: wrong meaning, wrong subject/object, reversed requests or favours, wrong negation, tense or conditional, missed or invented facts, dropped ends of sentences, wrong names/terms (glossary), numbers, guessed gender, choices that do not match the reply that follows, continuity with neighbouring rows and scenes, softened insults, variants that no longer work alone. Do not rewrite for taste.
Write only the rows you change to `work/translation/en/raw/sNN.r1.txt` (`number|English`, complete row, markup and %s kept).

## Pass r2: editorial and proofreading
Read the English as an American player who knows no Japanese, with the Japanese at hand. Look for: unclear or stiff lines, calques, lines that do not follow from the one before, wrong register for the character, inconsistent voice, overused fillers ("...", "Heehee", "you know", "my, my") or the same sentence shape again and again, jokes that do not land, repeated words, typos, punctuation, capitals, American spelling, terms and names. Keep the meaning, each deliberate fragment, and good lines as they are. Change what is weak, not what is merely different from your taste.
Write only the rows you change to `work/translation/en/raw/sNN.r2.txt`.

## Both
Limits as in the translator brief. Finish with `python tools/batch.py check sNN` (0 problems; it includes your file). Never edit `sNN.txt` or another pass's file; no scripts that write English; no emulators or builds; commands under 30 seconds; `PYTHONUTF8=1`.
Report in at most 12 lines: rows examined / rows in batch per slice, rows changed, serious errors found (row numbers, kind), points for the lead.
