# Style guide: Busou Shinki Battle Masters Mk. 2 (English)

Files: `glossary.json` (names and terms), `items_full.json` (every shop item with suffix), `characters.json` (voices), `default_names.json` (8-character default Shinki names). Use their spellings exactly. `source: "guess"` means unconfirmed, not optional.

## Text rules
- American spelling. Half-width ASCII only: `...` not the single ellipsis character, straight quotes `'` `"`, hyphen `-` or ` - ` for a dash. No hearts or full-width characters; keep ♪ and ~ where the Japanese has them (sparingly).
- Keep `%s`, `%d`, `{r}...{/r}` and other codes. `%s` is a player or Shinki name of up to 8 characters; never attach an article or gender to it.
- One row in, one row out. Keep fragments and interruptions as fragments.
- Restore subjects and verbs that Japanese drops. Use contractions unless the voice is formal.
- Do not soften insults, threats, or crude jokes.
- Limits: speaker plate 18 characters, opponent list 20, item 26 (about 20 is comfortable), default name 8.
- Rows such as "No.082 ... F class ... before battle" are developer labels. Translate them plainly and report them.

## Honorifics and address
- No -san, -kun, -chan, -sama, -senpai. Show closeness or respect through tone, titles and first name / surname.
- Exceptions, because they characterize: "Evil-tan", "Sho-nyan", "Akkun", "Micchan".
- マスター = "Master", capitalized, for every Shinki and in every use of the role. ご主人様 = "Master" too. オーナー = "owner".
- Name order is Western: Hazuki Takehime.
- 先生 = "Teacher" (Setty), otherwise "Doctor" or "Professor" by context. 旦那 = "boss" (Rean). 旦那さま = "my darling" (Silfa).

## The player
- Silent, customizable Master. Default: no he/him/she/her, no "sir", no "man of the house". Use "you", "they", "that Master", or %s.
- The route files (`event_*`) do treat the player as male in places (choices with "ore", strangers saying "nii-chan", Altines asking about a girlfriend). Keep the meaning there: "buddy", "mister", "You don't have a girlfriend, Master?" Do not add gender anywhere else.
- Player choices are short, natural and unmarked: "I'll leave it to you, Hazuki." 俺 = "I".

## Shinki
- "Shinki" is singular and plural, capitalized. A Shinki is "she", never "it", unless a villain means to insult her. This includes Shun, who says "ore".
- X型 = "X type" ("a Howling type", "Strarf types"); short form "a Howling". The motif names are "Dog Type Howling", "New Angel Type Arnval Mk.2".
- In `battle_ura_mk2`, speakers id54, id55 and id56 are the player's Shinki in variant blocks, one line per type. Keep each variant in its own voice; see `characters.json`.
- id29 is the nameless Shinki. Do not use the name Astraea before the story does. Do not hint that Okuni is Okugata, that Hell Mask is Kiyoshi Sado, that Absolute is Jonsen, or that Ringo is a boy.

## Verbal tics
- Suggest tics through rhythm and word choice. Do not paste "desu", "nanoda", "aru" or "degozaru" into English.

| Tic | Who | English |
|---|---|---|
| nanoda / noda | Maochao type | bouncy short sentences, "yep", "for sure" |
| desu wa / masu no | Yda, Rottenmeier | lofty upper-class English |
| nano desu | Altlene | sweet, over-complete sentences |
| ssho | Estoril | "right?", "y'know" now and then |
| ara ara / ufufu | Ianeira | "My, my" / "Heehee" |
| desuu | Tamako | drawled, sing-song |
| nyan / nya | Evil, Strarf's persona, Mion, Mao, Komomo, Bengal | keep "nyan" / "nya" |
| nyo, nyoro, myaa, dori | Arrows, Tanya, Nana, Bell | keep the tag, at most once per page |
| de arimasu | Takuuchi | soldier's English, "sir" |
| ssu | Kakizaki, Kurata | "sir!", eager junior talk |
| washi / ja, warawa | old men, Ginchiyo, Levia, Miko | light archaisms, no "thee / thou" |
| de gozaru, court speech | Kuzunoha, Kartin, Maro | period-drama English |
- Kansai (Takemoto, Cherry, Tamamo), Kyushu (the Kyushu Riders, Yuri, Mari), Nagoya (Uiro) and Kyoto (Hinazuru): colloquial English with a consistent folksy flavor. No real-world accent, no phonetic spelling.
- Foreigners (Silver Clay, Ninu Mackenzi, Zhao Feiyan): lively, slightly simplified English, never mock accents.

## Catchphrases, sounds, interjections
- "Ride on!" for ライドオン as a shout. 覚えておけ = "Remember this!" 参上 = "has arrived!"
- えっ = "Huh?" / "What?"; はぁ？ = "Huh?!"; うぅ = "Ugh" / "Nngh"; ふぅ = "Phew"; ちっ = "Tch"; よし = "All right!"; あの = "Um"; ほら = "See?" / "Here"; やれやれ = "Good grief".
- Laughs: ふふ "Heh" or "Heehee" by voice, ははは "Hahaha", フヒヒ "Heh heh heh", ブヒヒ "Oink-heehee", オッホッホ "Ohohoho", ほっほっほ "Ho ho ho".
- Stretch screams to at most 5 repeated letters: "Waaaah!" Sound effects become English words: "Boom!", "Clang!".
- Use at most `?!` or `!!`. Never `?!?!`.
- Names of Rail Actions, weapons and cups are capitalized without quotes. Quoted Japanese terms in 『』 take double quotes.

## Numbers and money
- 1,000 Shinki Points in dialogue; "1,000 pts" in tight menus. Yen: "200 yen". Club Valhalla bets "real money".
- Spell out one to nine in dialogue, digits from 10 up. Digits always for stats, scores, F classes, ranks and matches (3-on-1).
- F0, F1, F2, F3: F3 is the lowest class, F1 the title class, F0 the extra class above it.
- "Obtained" popups: "Obtained X!" LOVE popups: "Howling type's LOVE has reached 15."

## Items, titles, menus
- An item is its base name plus the suffix with no space: "Vajra+SP". Take it from `items_full.json`. Never expand the suffix.
- Menus use Title Case, help lines are full sentences with a period. Imperative for actions: "Edit Gear".
- Player titles built on a category: Xマニア "X Maniac", Xマスター "X Master", X神 "X God". Unlock text for events: `Cleared "Event Title" (Howling)`
- Event titles are in `glossary.json` (type `title`) because two files share them.

## 40 key terms
| Japanese | English | Japanese | English |
|---|---|---|---|
| 神姫 | Shinki | 武装 | gear |
| マスター | Master | オーナー | owner |
| 神姫バトル | Shinki Battle | ライバル | Rival |
| 神姫センター | Shinki Center | ゲームセンター | Arcade |
| 自宅 | Home | ジャンクショップ | Junk Shop |
| クラブ ヴァルハラ | Club Valhalla | 裏バトル | underground battle |
| 公式バトル | Official Battle | Ｆバトル | F Battle |
| 予選 | Qualifier | 出場権獲得バトル | Entry Battle |
| 神姫ポイント | Shinki Points | 素体 | body / Shinki body |
| レールアクション | Rail Action (RA) | アタックチェイン | Attack Chain |
| ライドオン | Ride On | ライドレシオ | Ride Ratio |
| ライドマックス | Ride Max | ブーストゲージ | Boost Gauge |
| ジャストガード | Just Guard | アビリティ | Ability |
| 火器 | Firearm | 光学 | Optical |
| 武装ランク | Gear Rank | 称号 | Title |
| ＣＳＣ | CSC | クレイドル | Cradle |
| 筐体 | battle console | ＲＯＧ | ROG (Ride-On Gear) |
| 違法改造 | illegal modification | アプリ | app |
| ミミック | Mimic | トライファントム | Triphantom |
| 四凶 | Four Fiends | 真紅女帝 | Crimson Emperor |
| 大剣 | Greatsword | 小剣 | Short Sword |
| 粒子ブラスター | Particle Blaster | 浮遊機雷 | Floating Mine |
