# Open points from translation, for the reviewers
- s00: rows 1-8 two "????" voices; 344 "friends have been awaiting your visit" vs friends also visiting; s03 170 stray line.
- s02: rows 269 and 274 carry Pervy Pig's name plate in the game but are Miranda's lines (check in game; plate fix possible in insert.py). 570 "her" = Astraea? 333 "headquarters". 317 item name should follow items_full.json.
- s03 78-169, s02 585-702: variants by type; some rows are shared by several types: keep them neutral.
- s04 344 has three %s (player, player, Shinki?): check in game.
- s09 548: labelled as the player's Arnval but spoken by a stranger who bumps into Sanae (plate wrong in the original). Wolfgang is Sendagaya's own Howling, not Ricky.
- s09, s00 second passes were partial: accuracy review must cover every row there.
- Speaker plates wrong in the original stay as they are unless listed here as corrected.
- t07 570, 617, 629, 631, 1121 are longer than the nominal field: check in game.
- "You have cleared the first part of X's events!" popups: wording to be unified over all routes (s05 wording wins).
- Two %s on one displayed line are split over two lines automatically (textlib.wrap_page).

## Rulings by the lead (apply in every pass)
- ♪ is allowed where the Japanese has it, one space before it; no need to add or remove any.
- Player choices: the final single period of a one-sentence choice is removed by script; do not touch.
- Route and LOVE popups ("You have cleared...", "...LOVE has reached N or higher!", "Obtained ...") are unified by script; do not touch their wording.
- Player's gender: neutral, also "man"/"dude" as address is avoided; the male wording in event routes stays only where the Japanese says it outright.
- "Shinki Shop" with capitals. F大会会場 = "F Tournament venue", Fバトル会場 = "F Battle Arena".
- "bombing" once foul play is known, "explosion" before.
- Rows shared by several types stay neutral (they have `=` repeats elsewhere).
- "the arcade" lower case in dialogue (script does it); "Arcade" is only the menu/map label.
- s10 "Mike" (racer, ミケ) stays.
- Stutters: "W-well" (second part lower case unless a name or "I"): by script. "down futon" -> "down comforter": by script. "Mister Friend" -> "Mr. Friend": by script.
- Kotetsu calls the Shinsengumi Chief "ma'am". 下部惟平 = "Ihei Shimobe" (the script gives the reading).
- "No.0xx, F Class, before battle, 2nd time onward" (all batches word these developer labels alike).
- Inawashiro, Hyakutake, Kempf, Tachibana, Kuzuryu, Yin-Yang Bear, Uiro, Takeru, Haruna: no pronoun in dialogue unless the Japanese or their profile (t01) settles it.
