# PT-BR translation (CyberLifePlus): status and checklist

*Em português: [`TRANSLATION-STATUS.pt-BR.md`](TRANSLATION-STATUS.pt-BR.md).*

**Current version: 1.36.** All the dialogue of the game is in Portuguese: story, NPCs, phone calls, match lines and
profiles. The survey gives **99.4 %** of the text translated. The work left is of three kinds:

1. **Images in English:** buttons, banners and screens that are drawings, not text, and that CyberLife left in English.
2. **Checking in the game** what has only passed `check` so far (the automatic check of room and width).
3. **Loose ends:** names that may not even show, the HD font and the credits.

| If you want to… | Go to |
|---|---|
| know what to do now | [What is left](#what-is-left) |
| know whether something is already translated | [What is done](#what-is-done) |
| see the percentages | [Numbers](#numbers) |
| know how a name or a button is written | [Translation conventions](#translation-conventions) |
| run the tools | [How to continue the translation](#how-to-continue-the-translation) |
| understand room, accents and formats | [Technical text rules](#technical-text-rules) |

**How to keep this page.** Each open item has a fixed code (T1, J3…), to quote in conversations and commits. When one is
finished, take it out of "What is left" and add a line to "What is done", with the version. What is found along the
way becomes a new item, with the next free number. The details go to the [diary](../development/DIARY.pt-BR.md) (in
Portuguese), which has an entry per step. Its older entries speak of "phases", the way this list used to be split:
1 story, 2 interface, 3 font, 4 optional content, 5 volume and 6 check in the game.

## What is left

### Translate (T): images

In the survey of 2026-12-30, 469 images changed by CyberLife had no edit of ours (289 after v1.34). Some of them are
already in Portuguese or are only icons; the ones that still have English are below, by screen. The number is that of
the images in the group, counting a few icons without text.

- [ ] **T2. Training** (32): the Naniwa and Inabikari courses ("Attack Course", "Speed course cleared!") and the
  special training with its result and stats. `pic3d/inabikari*`, `pic3d/tokkun_*`, `pic2d/menu/SVInabikari*`, `MMTk`,
  `_mbdn_bg00`
- [ ] **T3. Techniques** (41): the technique screen ("Learn special move", "Partner 1", "Not in your team!"), the type
  stamps (Drib., Block, Shot, Save, Skill), the technique binder and teaching. `pic3d/menu_special_comand`, `waza_*`,
  `pic2d/menu/SMSpCmd`, `SMWd`, `SMWazaBinder`
- [ ] **T7. Scout, trades and contact map** (60): "Transfer", "Do you want to recruit?", "Friendship", "New player",
  "Please insert a coin", the trade's save messages. `pic3d/trade`, `scout`, `replaceunit.pkb`, `ps_*`, `jinmyaku`,
  `capsule`, `pic2d/menu/SMJinmyaku`, `jmup_bg00`
- [ ] **T9. Matches over a connection** (30): rules ("Game Time", "Extra Time", "15 Min/half"), members, uniform,
  result and profile. `pic3d/wc_*`, `pic2d/menu/MMProfd`, `MMProfu`
- [ ] **T12. Leftovers with a difficulty of their own:**
  - the "MAX Ability" and "Ability+Boost" stamps (`SMStat:MSUP_F13`);
  - "(A) Continue" at the end of a match (`MPSPrd:RST_DN_B01`), in sprite pieces that the fixed width of `image.py`
    cannot lay out;
  - the Superlink and Premium Link logos (`SLDN_T00`/`T01`, in `MTSWiM` and `wc_dl`). T00 has a "From C3 Corp" in place
    of the reading ツー・スリー; `image.py` cannot yet erase over a transparent background and over the circle;
  - "Oooh!" (`script/mln_i00`)
- [ ] **T14. Images CyberLife left in Japanese:** never looked at one by one, in `pic2d`, `pic3d` and `obj2d`
- [ ] **T15. Place names in the scripts** (~85 names, ~190 places of `eve`): CyberLife left them in English ("Sea Snake
  Harbor", "Hill Behind", "Raimon Station") and they show on the top screen's sign. Use the map's names (v1.34)
- [ ] **T16. Penalty duel button in Japanese:** パワーON! and あと (`MPSActPk`)

### Investigate or decide (I)

- [ ] **I1. Long names in the lists:** the top screen's cards and the duel's left side cut the name after 10 letters,
  and the right side at 40 px. 64 names are wider than 40 px ("Fujibayashi", "Hashiratani"). Shorten or leave?
- [ ] **I2. Kana readings of the names** (~2,240, in `unitbase*.dat`): where do they show? Only then decide whether to
  translate them
- [ ] **I3. Place names of `fieldinf.dat`** (149): do they show to the player? They look like internal labels: some are
  cut mid-word, and not even the English patch translated them
- [ ] **I4. Names on the practice match map and in the premium conditions:** does the game show these, or those of the
  main tables, by the id next to them? `ov089` picks between `premiumcondition.dat` and `_hurri.dat` by the byte
  0x020A0640+0x89
- [ ] **I5. Technique descriptions on other screens:** `ov045`, `ov063` and `ov080` also read `command.STR`. Do they
  show the text like `ov109`?
- [ ] **I6. ARM9 texts** (15): a mod cannot change it today (`from-dump`/`check` require the original ARM9). Needs a
  change in the port

### Check in the game (J)

Everything here is already translated and passes `check`. It still has to be seen on screen, and the items are grouped
by what it takes to get there.

**Playing a battle or a match**

- [ ] **J1. Duel and field battle to the end:** the technique and tactic buttons (with a mark, and the long names over
  the stripes), the names in the animations, the notices ("Falhou!!", "Em cadeia!!"), the instruction bands, the
  bubbles, "Garra", "Rever" and the result banners (v1.25, v1.27–v1.29)
- [ ] **J2. A whole match:** team names (score, line-up, "Formação") and pitch names, 1T/2T/1P/2P, the end-of-period
  banners, "Impedimento"/"Falta", the players' lines, the labels of who speaks in matches 34010007 and 34010022, the
  match menus and the formation notices (v1.4, v1.10, v1.14, v1.20, v1.23, v1.25, v1.28, v1.31). If the `ov001`
  periods do not show, the drawer is the furigana parser and they go in pairs
- [ ] **J3. Tournament:** texts, cups, buttons, tables, brackets and the images of the screens (v1.13, v1.26, v1.31,
  v1.34)

**Walking around the game**

- [ ] **J4. Shop:** the title "Comprar: G-Mart Inazuma" (does the verb show through the furigana parser?), buying,
  selling and equipping (v1.13, v1.23); the buttons, "Não vende" and the "un" next to the amount (v1.34)
- [ ] **J5. Training and technique teaching:** the result (`ov096`), the messages (`ov064`) and the descriptions
  (`ov045`) (v1.13, v1.14, v1.23)
- [ ] **J6. Bag with items in it:** names and descriptions of items and tactics (the test save's is empty), learning a
  technique (v1.5, v1.10)
- [ ] **J7. Technique binder and list:** `ov112`, the list's title (`ov070`), stats of `ov109`/`ov110`, "Equipar" of
  `ov053`, `WAZA_B01` (v1.5, v1.23, v1.26)
- [ ] **J8. Team menus:** Equipment, the Formation screens, Copy/Open, "Número da camisa" and "Mestre" on the card
  (v1.9, v1.23); the uniform confirmation and Você/Rival, which need a uniform in the list (v1.21)
- [ ] **J9. Chests and doors** (v1.12): a chest near the test save is still to be found. The text should show whole,
  without the leftover readings
- [ ] **J10. Objectives:** 217 of the 225 were only simulated
- [ ] **J11. Tutorial screens** (86, v1.32), the help's buttons (`SYDN_B00`) and "Pegue a caneta!" (v1.31)
- [ ] **J12. Story:** chapter titles, "A seguir...", the buttons of `jsd_w01`/`hmd_w02`/`mln_w04` (v1.31), the 9 video
  subtitles (v1.18), the Fideo and Rococó events (v1.18), the recruitment phone calls (v1.20), the scout, the routes
  and the NPCs (v1.18)

**With a more advanced save** (locked in the test one)

- [ ] **J13. Extras:** the other 57 gallery titles, the Collection, the movie link and the phone link (v1.4–v1.7),
  with the password and explanation screens (v1.34)
- [ ] **J14. Scout and contacts:** search, result, contact map and the other methods and places of the sheet (v1.11),
  the other rows of the binder (v1.21) and the blog's automatic posts, after recruiting someone (v1.24)
- [ ] **J15. Battle routes and practice matches:** conditions (`ov104`) and windows `PRRD_W00`/`W03` (v1.5,
  v1.26); the buttons, the B/A/S goals and the notices of the screens (v1.34)
- [ ] **J16. Superlink 2→3 and Ogre Premium Link:** the tutorial and the premium buttons (v1.7, v1.8)

**With another console, or by forcing an error**

- [ ] **J17. Communication:** windows and notices, Team level, Team A/B, the panels after a download, Passing's Records
  and Tournament, trade buttons (v1.7, v1.8, v1.26); the team's name and emblem, "Partida com a CPU", "Campo da partida" and
  penalties (v1.34)
- [ ] **J18. Player titles:** seen on the Passing card ("Onze rival"). Do they show on another screen, and does plain
  text work there? (v1.8)
- [ ] **J19. Load and save failure messages** (v1.7): breaking both copies of a slot (bytes 0x200 and 0x8200) only makes
  it show as empty. Find out what the game checks, or force the error in the save HLE
- [ ] **J20. Travel maps** (v1.34): North Tokyo, South Tokyo and Japan seen, with the places already open in the test
  save. The other 22 are left, above all the Liocott one (short names in thin letters)

### HD font (F)

The HD font already works (see [below](#font-and-hd-text)). What can still get better:

- [ ] **F1. See the other paths in HD:** video subtitles, paired descriptions, binder, communication screens, `FONT12T`
  and `NNS_G2dCharCanvasDrawChar` (the hook is there, but no screen seen used it)
- [ ] **F2. HD text with the 3D at 1×:** the large picture exists only with the 3D above 1× today. A scale of the 2D's
  own (`[video] text_scale`?) would solve it without the cost of high resolution 3D
- [ ] **F3. Smooth edges:** mix the colours on the edge by the TrueType coverage, where the layer's effect allows it
- [ ] **F4. Savestate:** after a load, the text already on screen stays pixelated until the game draws it again
- [ ] **F5. New languages** (`translate.py new`): suggest the same `hd_fonts` as PT-BR
- [ ] **F6. Optional:** redraw `FONT12` on the same grid, in 1 bpp, for those who play at 1×

### Credits and release (R)

- [ ] **R1. CyberLife's permission** for their text and fonts to be in the repository as plain text and PNG (up to
  v1.15, only in patches)
- [ ] **R2. CyberLife's credits** with the members' names, links and the translation's version
- [ ] **R3. Check in the release** that `languages/pt-BR` is the result of `translate.py build pt-BR` (today a test only
  compares `mod.ini` with `language.json`)

### Left as it is, on purpose

These are not pending:

- **Passwords** that the player types or the code compares (`ScoutSpCode.dat` and overlays, see the technical rules).
- **Texts that never show:** the scripts' debug prints, "ファイター" (`ov082`), "Error", "Passing", "Download de time" and
  "Cancel" (`ov131`), `games.STR`, 2 descriptions without an item and 50 unused furigana readings.
- **3 names that cannot be shortened,** only in the base: Matsubayashi, Onigawara and Satanathos.
- **CyberLife's images:** the icons in place of the kanji (elements, technique, back), the games' logos, the technique
  level stamps (改, 真, V2, G2…), "Menu", "NEW", "Ranking", "LEVEL UP!!", "技LvUP!" and "TTP", what they had already
  done in Portuguese (loading and saving, title, `tn00`–`08`, `mbvr*`…) and the ones with no name in the list (`mbd_c` 228 and
  349, `tcd_c020`).

## What is done

One line per subject, with the version of the translation where it was finished. How it was done, the chosen texts and
what was seen in the game are in the [diary](../development/DIARY.pt-BR.md) (search for the version).

### Dialogue

- [x] **Story:** chapters 1–11, chapter 12 (Tenma), chapter openings (v1.1)
- [x] **Field messages,** shops, search machine, recruiting and inviting (v1.1); **chests and doors** (v1.12)
- [x] **Who speaks:** labels of the events (v1.1) and of the matches (v1.4)
- [x] **Objectives** of the top screen: 225, without overlapping letters (v1.3 and v1.18)
- [x] **Town NPCs,** scout and battle routes, Fideo and Rococó's extra events (v1.18)
- [x] **Phone calls and recruitment:** 7,631 places, 422 events (v1.20)
- [x] **Player lines in matches:** 19,797 places, 826 events, each team with its own way of speaking (v1.20)
- [x] **Lines only CyberLife's base had,** with too many rows in the box or junk at the end: 130 (v1.18)
- [x] **Video subtitles:** the opening song (v1.15) and 9 scene subtitles (v1.18)
- [x] **Fiction notice** of a new game: CyberLife had already done it

### Items, techniques and players

- [x] **Items:** 434 names and 820 descriptions; **tactics:** 43 names and descriptions (v1.2)
- [x] **Techniques:** names in romaji, the same in the list and the notebooks (v1.2), on the buttons (v1.28) and in the
  animations (v1.27)
- [x] **Descriptions in pairs,** so that they show in the game, and those of the techniques (383) and of the technique
  binder (378) (v1.5)
- [x] **Tables:** practice matches, binder, premium and route conditions, mini-match objectives (v1.5), cups (v1.13),
  shops (v1.23)
- [x] **Player titles:** 40 (v1.8)
- [x] **Player profiles:** 2,374 (v1.20)
- [x] **List names** only the base had (v1.30)
- [x] **Blog:** posts and comments (v1.18), automatic posts (v1.24) and images (v1.21)

### Text menus (overlays)

- [x] **Communication,** formation notices, quiz, scout and premium items: 312 texts (v1.4)
- [x] **Field menu,** friends, bag, match commands, learning techniques (v1.10)
- [x] **Scout, binder and contact map** (v1.11)
- [x] **Tournaments, records, equipment shop,** technique teaching and end of the match (v1.13)
- [x] **Training stats** and match periods, as abbreviations: CHU, FIS, CON, DEF, VEL, RES, COR (v1.14)
- [x] **What was left in English:** training descriptions, technique list title, stats, "Mestre", "Equipar",
  "Comprar"/"Vender" (v1.23)

### Images

- [x] **Extras:** gallery, generate password, movie link and altered save notice (v1.6), Collection (v1.7)
- [x] **Slot menu:** load and save failures (v1.7)
- [x] **Connect:** menu (v1.7), communication screens, Passing, download panels and link tutorial (v1.8)
- [x] **Team:** Friends, Equipment and Formation (v1.9); stats of the Friends (v1.18)
- [x] **Records and ranking** (v1.18)
- [x] **Uniforms and player binder** (v1.21); letters of the search by name (v1.22)
- [x] **Match:** `pic2d` screens, 59 (v1.23); `common.pkb` (v1.25); command and tactic buttons, clock, bands,
  "Impedimento"/"Falta" and result (v1.28); "Dupla"/"Tripla", the block banner and the やめる button (v1.35)
- [x] **Panel of the duel for the ball** (`pic3d/mbd_s.pkb`): "Técnica" and the team's name, 226 images (v1.36)
- [x] **The players' bubbles in a match** (`livetalk.dat`): 24 shouts, "Passe!", "Aqui!" (v1.35)
- [x] **Animations:** names of 354 techniques and 22 tactics (v1.27); play notices and 39 place names (v1.29)
- [x] **Formation, shop, bag and tournament:** titles, buttons, notices and tables, 47 images (v1.34)
- [x] **Practice matches, battles, settings, help list, name, emblem, passwords and quit:** 54 images (v1.34)
- [x] **Names on the travel maps** (`gmap01`–`gmap25`): 79 images (v1.34); the others already served ("Nara", "Hospital")
- [x] **Buttons repeated across the menus:** 88 images (v1.23) and 9 more (v1.26)
- [x] **Teams, pitches and story:** names in matches, chapter titles, tournament tables and brackets, "A seguir...",
  "Pegue a caneta!" (v1.31)
- [x] **Tutorial:** 86 screens (v1.32). Light shadows remain in some boxes, and a small "Confirm/Back" in `tt38`

### Font and HD text

- [x] **Frozen metrics** (2026-11-04): the letters' widths do not change, so no line has to be redone
- [x] **HD font** (2026-11-04, `runtime/src/text_hd.cpp`): with the 3D above 1×, the letters are drawn at high
  resolution with Atkinson Hyperlegible, in the same place. Format in [`MODS.md`](MODS.md), "HD text"
- [x] **The player's choice** (2026-11-05): pixel font (default) or Atkinson

### Changes in the port

- [x] **Lone letters in the furigana parser** (v1.23, `ruby_parse`): half-width names ("Kanon") no longer disappear
- [x] **Position of text without furigana** (v1.20, `ruby_window`): profiles and descriptions 5 rows higher
- [x] **The binder's search by name** (v1.22, `name_initial`, `name_list`): it no longer hangs and is in alphabetical
  order
- [x] **Place and objective kept in the save** in another language: replaced by those of the language in use. The load
  screen's card only changes after saving again

- [x] **Letters stuck together in the field menu and the bubbles** (v1.35, `font_draw_text`): 1 px between narrow
  letters. The game in Japanese does not change

### Tools

- [x] **Language format** (2026-10-31, [`TRANSLATING.md`](TRANSLATING.md)): only `.json` and `.png`, with the mod made
  by `translate.py`; it works for any language, on top of the original game

## Numbers

Measured on 2026-12-30, at v1.33, with `python3 tools/text.py survey build/boej.pak languages/pt-BR`.

| | Japanese in the original | Still in Japanese | Translated |
|---|---:|---:|---:|
| Everything, with repetitions (what the player reads) | 784,517 | 4,421 | **99.4 %** |
| Unique texts | 430,427 | 2,340 | **99.5 %** |

The 4,421 characters left:

| Area | Where | Left | What they are |
|---|---|---:|---|
| Player names | `logic/unitbase*.dat` | 1,947 | almost all "未定" (undecided) |
| NPCs | `evet` 36xx | 996 | not lines that `text.py` reads |
| Place names | `logic/fieldinf.dat` | 984 | maybe internal only (I3) |
| Menus in the code | overlays | 449 | passwords, internal names and leftovers |
| Item descriptions | `logic/item.STR` | 22 | 2 texts no item uses |
| Script strings | `eve.pkb` | 19 | unused furigana |
| Other tables | `logic/*` | 4 | a password |

Every other area is at 0. The total over time, with repetitions:

| v1.0 | v1.1 | v1.2 | v1.4 | v1.5 | v1.19 | v1.20 | v1.33 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 29 % | 32 % | 34 % | 35.2 % | 35.4 % | 46.0 % | 99.4 % | 99.4 % |

The way of counting changed a little in v1.2, v1.4, v1.5 and v1.19 (see the diary). From v1.6 to v1.10 and after v1.20
the work was almost all on images and on texts that were in English, which this count does not show.

### What the count leaves out

- **Images and English:** only Japanese is counted. A text in English counts as translated.
- **The video subtitles and the ARM9.**
- **Furigana:** the `[漢字/かんじ]` readings of the tables, the reading records after each line (`%1F`, `%2F`…) and the
  kana readings of the names.
- **What does not show:** debug strings (`■`, `%d`, `=`…), Japanese left after the NUL of a shorter translation, and
  code or graphics that look like Shift-JIS by chance.

It is an estimate: the dialogue and the script strings are read by their format, but the tables, the overlays and
the other packs are read by looking for NUL-terminated Shift-JIS strings, and kanji-only texts (names) may be left
out when they sit in the middle of code. A mod string that starts in the middle of an original string (after the
NUL of a shorter translation) is a leftover and does not count; in `command.STR` only the strings `command.dat`
points at count.

## Translation conventions

The dialogue uses the names of the Brazilian dub, not those of the tables (which came from an English patch).
Before translating a name, see how it shows in the lines already translated (`text.py lookup`).

### Characters, teams and places in the dialogue

| Japanese | Dialogue (PT-BR) | Note |
|---|---|---|
| イナズマジャパン | Super Onze | the tables say "Inazuma Japan" |
| イナズマイレブン (those of 40 years ago) | Lendários Super Onze | |
| 円堂 守 / マモルくん | Endo / Satoru | Endo's given name is Satoru in this translation |
| 鬼道, 不動, 久遠, 響木, 飛鷹 | Kido, Fudou, Kudou, Hibiki, Tobitaka | |
| 音無 / 木野 / 冬花 (フユッペ) | Haruna / Aki / Fuyuka | by the given name |
| 目金 / メガネ | Quatro Olhos | |
| ミスターＫ | Senhor K | |
| 監督 X | treinador X | |
| 必殺技 / 秘伝書 | técnica / caderno de técnicas | |
| ゴッドハンド | Mão Fantasma | technique names in the dialogue follow the dub |
| オルフェウス, ナイツオブクィーン, ザ・キングダム, ジ・エンパイア, リトルギガント | Orfeu, Cavaleiros da Rainha, O Reino, Império, Pequenos Gigantes | |
| ビッグウェイブス / ネオジャパン / チームＫ | Grandes Ondas / Novo Japão / Time K | |
| ライオコット島 / コトアール | Liocott / Cotarl | |
| 河川敷 / 商店街 / 合宿所 / 宿舎 | rio / bairro de lojas / alojamento / albergue | |
| 稲妻町 / 裏山 | cidade de Inazuma / Colina Oculta | |
| イナズマキャラバン / イナズマジェット | Caravana Relâmpago / Avião Relâmpago | |
| 松風 天馬 / 空野 葵 / 如月 まこ | Tenma Matsukaze / Aoi Sorano / Mako Kisaragi | |
| 天空の使徒 / 魔界 / オーガ | Mensageiros do Céu / inferno / Ogro | in the tables, オーガ = Ogre |

### Game terms

| Japanese | Portuguese |
|---|---|
| ねっけつポイント / ねっけつ特訓 / ゆうじょうポイント | pontos de garra / treino de garra / pontos de amizade |
| 人脈システム / ひきぬき / ガチャ | mapa de contatos ("Contatos" in the menus) / Contratar / Máquina |
| 超次元トーナメント / 対戦トーナメント | Torneio Especial / modo torneio |
| エクストラ / プレミアム / エキシビション対戦ルート | rota extra de jogos / rota premium / rota de exibição |
| イナズマシンボル / いやしのハーブ / ピンバッチ | Símbolo Inazuma / Erva Curativa / broche |
| ペンギーゴ / 稲妻ＫＦＣ | Penguigo / Inazuma KFC |
| ウェア, ユニフォーム / スパイク, シューズ / グローブ | uniforme / chuteira / luvas |
| ミサンガ / ペンダント | pulseira / pingente |
| 秘伝書 (item) | caderno de técnica (de chute, defesa, goleiro, ataque) |
| キック / ガード / ボディ / コントロール | Chute / Defesa / Físico / Controle |
| ガッツ / スピード / スタミナ | Coragem / Velocidade / Resistência |
| 火 / 風 / 林 / 山 | Fogo / Vento / Floresta / Montanha |
| イレブン (player titles) | Onze |

### Buttons

| Japanese | Portuguese | Japanese | Portuguese |
|---|---|---|---|
| はい / いいえ | Sim / Não | えらぶ | Escolher |
| けってい | OK | つかう | Usar |
| もどる | Sair ("Voltar" does not fit) | へんこう | Mudar |
| おわる | Fim | そうび | Equipar |
| やめる | Parar | チェック, みる | Ver |
| コマンド | Menu | せってい | Opções |
| かんりょう | Concluir | おぼえる | Treinar |
| いれかえ | Trocar | つかえるひと | Quem usa |
| きりかえ | Alternar | つぎへ / まえへ | Próx. / Ant. |
| もらう | Pegar | とじる | Sair |

### Technique and tactic names

**Not translated, but kept in readable romaji**, like "Majin the Hand":

- a Japanese word becomes romaji: "Sabaki no Tettsui", "Tsuchidaruma", "Ushiro no Shoumen";
- katakana from English stays in English: "God Hand", "Pegasus Shot", "Phantom Shoot";
- ごう becomes "gou", without a hyphen: "Koutei Penguin 2gou", "Inazuma 1gou".

The name is the same in the list (`command.STR`), the notebook (`item.dat`), the buttons and the animations, including
capitals and order. The dialogue lines follow the dub ("Mão Fantasma") and stay as they are.

### Team names in the tables

- Katakana from English stays in English: "Gemini Storm", "The Woods", "Dark Emperors", "Unicorn".
- A Japanese proper name stays in romaji: "Senbayama", "Manyuuji", "Zetsu Yoroshiku".
- What the dub translated follows the dialogue: Novo Japão, Grandes Ondas, O Reino, Império, Orfeu, Time K, Time
  Garshield, Anjos Caídos, Leões do Deserto, Dragões de Fogo, Mensageiros do Céu, Exército Infernal Z, Alien A/B.
- Schools: 帝国 = Imperial, 真・帝国学園 = Novo Imperial, 尾刈斗 = Sobrenatural, 野生 = Selvagem, ネオ雷門 = Nova Raimon,
  オーガ = Ogre.
- Descriptions become Portuguese: 代表 = Seleção (da Ásia, da Europa, Mundial…), 選抜 = Combinado (Comb.), 女子選抜 =
  Seleção Feminina, ベンチーズ = Reservas, キャッピキャピ = Patricinhas, ○メガネ○ = Quatro Olhos, 雷門ＯＢ = Ex-alunos
  Raimon, システム予約 = Reservado.
- What does not fit on the map (93 px) and in the binder (90 px) is abbreviated: "Cav. da Rainha", "Peq. Gigantes",
  "Mensag. do Céu".

### Place names

- A school as a place gets "Instituto": 帝国学園 = Instituto Imperial, 真・帝国学園 = Novo Instituto Imperial,
  星の使徒グラウンド = Campo do Instituto Alien. The others go by the team name.
- ～スタジアム = Estádio ～, with the animal in Portuguese like the island (Hidra, Lince, Pavão, Condor, Tartaruga). Ｆ =
  Fronteira; Titanic and Ogre stay.
- On the maps: ～港 = Porto ～, スタジアムへの道 = Caminho do estádio, 市街地 = Cidade, 埠頭 = Cais, 大雪原 = Planície
  nevada, 宿舎前 = Albergue, 店舗通り = Rua das lojas, 噴水通り = Rua da fonte, 空き地前 = Terreno baldio, メインストリート
  = Rua principal, Ｙ字路前 = Bifurcação em Y, 銅像広場 = Praça da estátua, 駅前広場 = Praça da estação, スクラップ広場 =
  Ferro-velho, 路地裏 = Becos, 下道 = Rua de baixo, 虎ノ屋 = Restaurante Tora, 星の使徒研究所 = Instituto Alien.
- ～エリア = Área ～ (italiana, do Brasil…).
- 河川敷 = Beira do rio, 商店街の空き地 = Terreno do bairro de lojas, シカ公園 = Parque dos Cervos, 樹海 = Floresta do Fuji,
  裏山 = Colina Oculta, ナニワランド = Naniwaland, ナニワ地下修練場 = Subterrâneo de Naniwa, ガルシルド邸 = Mansão Garshield,
  ヘブンズガーデン = Jardim Celestial, デモンズゲート = Portão Demoníaco, 伝説の地 = Terra lendária.

## How to continue the translation

The PT-BR translation is made like any other language ([`TRANSLATING.md`](TRANSLATING.md)): everything
is in `translations/pt-BR/` and `languages/pt-BR/` is **made** from it by `tools/translate.py`, over the CyberLife
base (`translations/bases/CyberLife/`, their v1.0). Do not edit `languages/pt-BR/` by hand: what is not in
`translations/pt-BR/` disappears on the next `build`. There you find:

- `language.json`: the language, the mod's name, version, authors and description (they go into `mod.ini`), the
  accented letters and their bytes;
- `texts/<group>.json`: the lines, one file per group (`3300.json`, `mcht.json`…), like
  `{"evet:33000301:4": "Alô?\\nÉ do Super Onze?"}`: the place of the line (file, entry, offset of the text) and the
  Portuguese. In the tables the place is `item.STR:offset`, `item.dat:record`, `tacticscmd.STR:offset`,
  `rpgtitle.STR:offset`, `command.dat:record` (technique name), `command.STR:offset` (description),
  `sp_binder.dat:record`, `movie_view_f.dat:record`, in the subtitles `op00f.dat:record` or, in the record tables,
  `gamerule.dat:offset`; in the overlays, `ov057:0xa4dc` (`overlays.json`). Since 2026-10-31 the files also have
  CyberLife's text (exported with `text.py export`: 10,078 lines), not only what was translated here;
- `font/`: CyberLife's fonts (`FONT12`, `FONT12T`, `FONT8`) as PNG + JSON;
- `images.json` (text written over images) and, if any, `images/` (whole redrawn images).

**None of the Japanese text goes into the repository**: `text.py` refuses translations with Japanese, only writes
lists with the game's text inside `build/` (ignored by git), and a test (`tools/tests/test_text.py`) checks the
`translations/` folder. `""` marks a line skipped on purpose.

```sh
# 1. what is left in a group, with each line's room and the translated lines around it (in build/text/)
python3 tools/text.py extract build/boej.pak languages/pt-BR build/text --only 3300 \
    --translations translations/pt-BR
#    (or: translate.py todo pt-BR --japanese --only 3300, which also lists the 3 names only the base has)

# 2. how a name or term already shows in the finished lines (names and techniques: follow the dialogue, not the tables)
python3 tools/text.py lookup build/text 綱海 ゴッドハンド

# 3. write the Portuguese in translations/pt-BR/texts/3300.json and check (fonts, lines and images)
python3 tools/translate.py check pt-BR

# 4. raise "version" in translations/pt-BR/language.json, make it in languages/pt-BR and measure again
python3 tools/translate.py build pt-BR --install
python3 tools/text.py survey build/boej.pak languages/pt-BR
```

`check` refuses a line that does not fit its room, that goes past 3 lines in the box (with the game's automatic
wrapping), that loses a `%s` or that uses a character outside the font. `build` starts from the base, writes the
fonts, lines and images as patches, makes `mod.ini` from `language.json` and checks the mod (`mod.py check`);
`--install` replaces `files/`, `overlays/` and `mod.ini` of `languages/pt-BR/` and leaves the READMEs. `text.py`
covers the dialogue (`evet`, `mcht`) and the script strings (`eve`, `mch`), the items (`item.dat`, `item.STR`), the
tactics (`tacticscmd.STR`), the player titles (`rpgtitle.STR`), the techniques (`command.dat`) and the video gallery
(`movie_view_f.dat`), the video subtitles (`movie/txt`), the record tables (`RECORDS`), the overlay strings, the
players (`unitbase*`) and the shop names (`ShopName.dat`). A table it does not cover (`BattleRouteTitle.dat`…) needs
a new converter in `text.py` before being translated: a hand edit in the mod is lost on the next `build`.

The text on images is in `translations/pt-BR/images.json` (format at the top of `tools/image.py`); to find the text
and the coordinates:

```sh
# the images as PNG (the game's colour indices); only in build/
python3 tools/image.py export build/boej.pak languages/pt-BR build/images/retail --retail --only 'pic3d/option'
# after writing the edits: what does not fit, and a preview of the edited images
python3 tools/image.py check build/boej.pak languages/pt-BR translations/pt-BR --png build/images/check
```

## Technical text rules

For those who work on the tools or run into a limit of `check`. The basic rules for those who only translate are in
[`TRANSLATING.md`](TRANSLATING.md), "Text".

**Two terms used all over here.** The **furigana parser** is the game's routine that draws text with readings above it;
in the original it drops 1-byte letters. That is why some texts are written **in pairs**: each letter with an invisible
spacer (0xDF), which doubles the room they take. The rest goes in **plain text**.

### Dialogue and scripts

- **Where a line is:** the event script (`eve.pkb`) points at each line with a `"@offset,length"` string. The
  length is that of the line plus the furigana records after it. A translated line may take all that room (the
  record's header stays intact and the text goes up to the NUL), but cannot go past it. In 41 entries the original
  translation moved the lines and updated these references (sometimes without changing the entry's size): what the
  mod's script points at always counts, not the position in the Japanese original.
- **Dialogue box:** `\n` breaks the line and `\f` starts another box. The game also wraps lines wider than ~226 px
  by itself (the 12 px font advances the glyph width + 1), but only shows **3 lines per box**: a fourth one
  disappears.
- `%s` (name) must stay in the line. The furigana markers (`%1F`…) go away in the translation.
- **Objectives** (the top screen's "Objetivo" strip and the save card): record 3 of commands 0x2019, 0x201A, 0x201C,
  0x201D and 0x2024 of the scripts (`eve.pkb`). The game draws the text into 4 sprites of 64 px placed every 60 px,
  meant for 5 Japanese letters of 12 px each. A letter only goes to the next sprite when it does not fit in the 64, so
  with narrow letters the last 4 px of a sprite fall over the start of the next (it was the "t" over the "e" in
  "aconteceu"). The 1 px gap between letters comes before each letter, except the first of a sprite. `text.py`
  recognizes these objectives, simulates the drawing (`objective_layout`) and, when writing, puts 1 px spacers next to
  the spaces so that no letter sits on another and the gap between words stays at least 4 px (`objective_fit`). The
  spacer is code 0xDF of `FONT12` (no text uses it), which `apply` leaves with no width. 0xCF is CyberLife's space (4
  px), used in its subtitles, scripts and tables as "letter, 0xCF, letter": do not touch it. Write the objective
  normally in the `.json`; if `check` refuses it, change words (the spacers also take bytes). In the original game
  each sprite shows the text 1 px below the previous one; the port fixes that (a `Font_DrawString` hook, see the diary
  of 2026-10-24).
- **Script strings (`eve.pkb`, `mch.pkb`):** each belongs to an instruction, and the command says what it is. 0x3019
  shows who speaks ("Senhor K", "Hibiki"); 0x2019, 0x201A, 0x201C, 0x201D and 0x2024 give the objective; 0x3070 only
  writes to the debug log ("■試合終了", "PK GK左ボール左×") and `text.py` leaves those out, also in the survey.
- **Strings that grow in the scripts:** `apply` rewrites the script (`ssd_rewrite`): the record grows (4-aligned, up
  to 252 bytes), the following ones move and the header gets the new sizes (word 2 = file, word 5 = data); the code
  does not change, because the instruction finds its strings by the record's id. A string's limit is the longest
  Japanese one of the same instruction (`script_rooms`): place (0x4037) 23 bytes, objective (0x2019–0x201D, 0x2024) 38
  to 43. As CyberLife did in the 393 scripts it grew.
- `evet.pkb` and `mcht.pkb` are not compressed; `eve.pkb` and `mch.pkb` are LZ10 per entry, and changing an entry
  means recompressing it and redoing the `.pkh` offsets (16-aligned; field 0x1C of the `.pkh` is the largest stored
  size).

### Fonts

- **Accents:** one byte each, in place of the half-width kana: à B1, á B2, â B3, ã B4, ç B8, é BA, ê BB, í BE, ó C4,
  ô C5, õ C6, ú CA; À D0, Á D1, Â D2, Ã D3, Ç D7, É D9, Ê DA, Ó AB, Ô AC, Õ AD, Ú A2. `º` and `ª` are not in the font.
- **Frozen metrics:** line breaks, spacers and abbreviations depend on the width of each letter. `font.py freeze
  translations/pt-BR` writes the metrics to `font/metrics.lock` (`cell`, `baseline`, line height and
  `left`/`width`/`advance` of the 1,605 codes), and `check`, `build` and a test refuse a different font. Only the
  drawing may change; after adding a letter, freeze again.
- **Only 1 bit per pixel:** `FONT12`, `FONT8` and `RUBI8` are read at 1 bpp and painted in a single colour; a 2 bpp font
  would come out scrambled. In `FONT12T` values 2 and 3 are outline and shadow, not greys. Smoother letters are only
  possible with the port's HD font.

### Items, techniques and players

- **Tables (`logic`):** a `.STR` keeps the texts in 32-byte steps; the `.dat` points at each one by index (× 32),
  and the game reads at most 128 bytes. The translation stays in the original's place and fits up to the next text.
  **Item, technique and tactic descriptions go in pairs** (the window uses the furigana parser; seen in the game):
  the place is the offset in the original, and one that does not fit goes to the end of the `.STR`
  (`put_description`), limited to 127 bytes. The names stay in plain text. Whether the game wraps these lines by
  itself is still unknown; `check` assumes it does not: each line (the translation's `\n` becomes the real break)
  must fit in the width of the table's own widest line, and at most its number of lines (`item.STR`: 2 of 200 px;
  `item.dat` names: 1 of 133 px). `[` is not allowed (it is the tables' furigana).
- **`item.dat`:** 1024 records of 0x2C bytes, scrambled (XOR 0xAD, 2-bit rotation and byte swaps; `unscramble` in
  `tools/ntr/text.py`, taken from `func_020748c8`). The name is at 0x00–0x1F and the index of the description in
  `item.STR` at 0x2A.
- **`command.dat`:** 512 unscrambled records of 0x24 bytes; the index of the name in `command.STR` is at 0x18 (the
  description's at 0x1A). CyberLife reorganized `command.STR` (the file grew) and wrote the names in full width;
  `text.py` does the same (write plain ASCII: it converts) and, if the name does not fit in its place, writes it at
  the end of the file and changes the index. Maximum width: 124 px, that of CyberLife's widest name.
- **Technique descriptions (`command.STR:offset` in the original):** the index is at 0x1A of the `command.dat`
  record. `ov109` reads item (`item.dat` +0x2A), technique and tactic (`tacticscmd.dat`, records of 0x14, +0x0E)
  into the same buffer: in pairs, 2 lines in the width of the item and technique descriptions (200 px).
- **Technique binder (`sp_binder.dat:record`):** `sp_binder.dat` has a 2-byte count and 378 records of 12 bytes,
  with the item id at +2 and the byte offset of the description in `sp_binder.STR` at +10 (the strings are packed,
  without 32-byte steps). `ov112` copies the description into 0x100 bytes and draws it with the furigana parser: in
  pairs, up to 255 bytes, 2 lines of 189 px. `apply` rebuilds the whole `sp_binder.STR`, one string after the other,
  and writes the new offsets (`put_binder`).
- **Players:** `unitbase.dat` has 2,582 records of 0x68 bytes: full name at +0x00 (28 bytes), the name in the lists
  at +0x1C (16; in the game, the nickname in kana: "えんどう", "マックス"), the reading at +0x2C (32) and, at +0x66, the
  index (× 32) of the profile in `unitbase.STR`. CyberLife put the surname at +0x1C and the kana nickname at +0x2C.
  `unitbase_npc.dat`: 512 records of 0x50, name at +0x00, short name at +0x10 (16 each) and reading at +0x20 (32).
  Each field is measured against its own originals (`FIELD_RULES`). The profile is drawn by the furigana parser
  (seen in the game: in pairs it shows whole) and goes like the descriptions: one that does not fit goes to the end
  of the `.STR` and `unitbase.dat` points there. The Japanese ones have up to 110 bytes with the furigana.
- **The binder's search by name (`logic/usearch.dat`):** the order of the file cannot change, because the game counts the
  players obtained by the position of each record (`func_0207371c`). The alphabetical order is done by the port.
- **Fixed record tables** (`RECORDS` in `text.py`; place `file:offset of the field`): the string stays in its
  field. `PracticeGame0F`–`9F.dat`: 34 records of 0x4A bytes, with two names (22 bytes) at +0x0C and +0x26, each
  after the id (+0x0A, +0x24); the width is that of both fields across the ten tables. `premiumcondition.dat`: 200
  records of 0x3C bytes, team at +0x04 (24); `premiumcondition_hurri.dat`: 0x40 bytes, team at +0x04 (24).
  `BinderData_O.dat`: 0x1C bytes, name at +0x04 (18). `BinderData_AREA.dat`: 36 records of 0x20 bytes, place at
  +0x04 (20). `gamerule.dat`: 64 records of 0x120 bytes, objective at +0x20
  (64 bytes, in pairs; it is the "Objective" of the street battles). `ClearCondition.dat`/`OpenCondition.dat`: 256
  records of 0x51 bytes, text at +0x01 (80 bytes, in pairs: about 39 letters). `TournamentName01`–`16.dat`: 3
  records of 0x14 bytes, name at +0x00 (19 bytes); `ov022` and `ov072` draw the name and then "カップ", and the width
  adds the 36 px of that suffix (`RECORD_AFTER`). The translation puts "Copa" at the start of the name, and the
  suffix became a space.
- **Shop names (`logic/ShopName.dat:line`):** one line per shop, separated by CR LF (`LINE_FILES` in `text.py`);
  the game reads the whole file, and `apply` writes it again. `ov062` draws "Comprar"/"Vender" (`ov062:0x7120`,
  `0x7128`, plain text) and the line, through the furigana parser, on a 128 px canvas with no pixel between
  letters: the line goes in pairs, up to 94 px (what is left after "Comprar"), and starts with ": ".

### Videos and blog

- **Video gallery (`movie_view_f.dat`):** 58 records of 0x74 bytes; the title is at +0x1B (88 useful bytes) and the
  number ("ＮＯ．１") at +0x0C. The game reads the title's furigana with a signed `char` (`func_ov016_020f24e8`):
  every byte from 0x80 up is treated as the first of two and copied with the next, and the rest of ASCII is thrown
  away. That is why `text.py` writes each one-byte character (letter, space, accent) paired with the 0xDF spacer,
  which draws nothing: the title takes twice the bytes (about 44 letters). The box does not put the pixel between
  letters, and the title goes from x = 16 up to 229 px wide.
- **Video subtitles (`movie/txt/*.dat`, place `op00f.dat:record`):** records `[u32 start frame][u32 end][u32
  size][text, NUL, zeros up to a multiple of 4]`, up to a start frame of 0xFFFFFFFF. The game reads the whole file
  (`func_ov016_020f2868`), so a subtitle may grow: `apply` rebuilds the file (`subtitle_file`). One line, centred
  under the video, through the same furigana parser as the gallery, but with 1 px after each letter, also after the
  0xDF spacer; the centring does not count that pixel, and with the spacer the lines came out shifted to the right
  and cut (seen in the game). That is why the subtitles are written as CyberLife did (`subtitled`): full-width
  letters (in the mod's `FONT12` they are proportional), the space as 0xCF paired with the next half-width letter,
  and an accent paired with the next letter (a space after an accent stays the plain space, `B2 20`, as CyberLife
  did; seen in the opening in "dá certo", v1.18). Up to 248 px; quotes (`"`) have no full-width form in the font.
- **Blog (`script/blogpost.dat`, `blogres.dat`):** fixed-size records with an 8-byte header. `blogpost.dat` has 45
  posts of 0x24E bytes: title at +0x08 (66 bytes) and text at +0x4A (516 bytes); `blogres.dat`, 64 comments of
  0x10A bytes, with the text at +0x08 (258 bytes; the empty ones are left out). The game goes through the furigana
  parser, and CyberLife wrote it as in the subtitles; `text.py` writes it so (`BLOG`), with `\n` as the real
  newline. A space after an accent stays a plain space (`B2 20`, as CyberLife): with 0xCF there, the post showed
  but the comment under it vanished (seen in the game). Size measured on screen (Dados →
  Blog → touch the post): title in one row of 200 px (the list of posts), text in 5 rows of 186 px (x = 63 to 251),
  comment in 2 rows of 190 px (x = 2 to 193). For the automatic posts `func_ov018_0211b288` copies the text to
  another buffer: a byte from 0x80 up goes with the next one, and only a lone `%` followed by `s` becomes the name.
  `BLOG` writes `%s` in ASCII and, before it, a space or an accent gets 0xDF as its pair (or it would take the `%`).

### Menus in the code (overlays)

The place of each text is `ovNNN:0xoffset` (`overlays.json`).

- **Room:** the recompiled code keeps the address of each string, so the translation stays in the same place and fits up
  to the original's NUL and 4-byte alignment (the zeroed words after it may be data). `text.py` only takes strings the
  overlay has a pointer to and that are outside the code (`tools/mod.py code_ranges`).
- **Messages** (`PAIRED`): they go to the `ov016` windows, through the furigana parser, in pairs. An accent carries the
  next letter in the pair, and `%s` stays whole for `sprintf`. The limits are the lines and width (with 1 px between
  letters) of the same overlay's original messages. Not every message goes through the parser: the one of `ov044`
  ("Precisamos de Endo!") does not.
- **Button labels** (`PLAIN_LABELS`): plain text, with 12 px per letter of the original. Those of one menu or column
  (`MENUS`) fit in the width of its widest original label. A single line: drawing stops at the `\n`.
- **Label screens** (`LABEL_OVERLAYS`: scout and binder): all in plain text, except what is in `LABEL_MESSAGES`.
- **`ov131` messages** (`DIALOG_OVERLAYS`): the dialogue box rules, with the break written as byte 0x0A (in the
  scripts it is the 2-byte `\n`).
- **`ov000` menus** (`MENU_OVERLAYS`): plain text. A pointer may give a whole list: the code passes the first string and
  the count, and the game finds the others after each NUL. Each string has its place (the offset in the original), and
  `apply` rewrites the list in sequence, without extra NULs, in its whole room (up to the next pointer); one without a
  translation goes as the mod has it.
- **Passwords** compared with what the player types stay in Japanese (`""`): "ゆうきがあれば" (`ov055`),
  "なつみぶか"/"ぜうすくろ" (`ov016`), "てんま" (`ov028`), "トンコツ" (`ov131`).
- **In the port,** the furigana parser also shows lone 1-byte letters (the `ruby_parse` hook), so plain text goes
  through it (the shop's verbs, `LABEL_RULES`). Outside the port it would vanish.

### Images (`images.json`, `tools/image.py`)

The drawn menus (buttons, banners, notices) are images. The format of the edits is at the top of `tools/image.py`.

**Where they are:**

- **`pic3d`:** the textures are in a `.SPL` (index) + `.SPD` (data) pair, or in a lone `.pac_`. Each is a compressed PAC
  (LZ10) with the texture (2, 4 or 8 bpp, the format written at the end of the PAC), the palette and the frames: a
  normal, selected, greyed-out button…
- **`pic2d`:** a `.SPF_` (index and data together, LZ10) or a `.pac_`, with palette, 8×8 tile map and tiles. The map
  does not say the width, which `export` guesses by the seams (`"width"` fixes it).
- **Packs with a hashed index** (`.pkh`/`.pkb`, like `common.pkb`, `mbv_c.pkb` and `mbd_s.pkb`): 16-byte records (CRC32 of the
  lower-case name, offset, size and the entry's first word), in hash order, with LZ10 entries aligned to 16. The known
  names are in `HASHED_NAMES` (`tools/ntr/image.py`).
- **PackNum packs of 2D images** (`pic2d/cmd`, `team`, `field`): the key is the number of the technique, tactic, team or
  pitch, and the width of each pack is in `PACK_CELLS`.

**How they are edited:** the edits start from the original Japanese image and only replace the edited entries in the
mod.

| Edit | What it does |
|---|---|
| `erase` | removes the text: each ink pixel gets the nearest non-ink one in the row, or the colour of a clean column (`from`), or the pixel of another image with the same background (`under`), or a single colour (`fill`) |
| `text` | writes with the mod's `FONT12`, centred, with a shadow (right and below) or an outline |
| `draw` | puts a small PNG of the translation on top; see-through keeps the image, and the game's art does not go into the repository |
| `keep` | puts back a rectangle as CyberLife left it |
| `frames` | repeats the edit on a texture's frames |

**How many tiles fit** (v1.35): in a match, the game puts the images of a screen one after the other in video memory and
swaps others in place. Extra tiles erase what comes next: the tactic's cost, the "BLOQUEIO!!" banner.

- In the packs of `PACK_CELLS` and the lone `.pac_`, each image keeps the original's number of tiles: `apply` fills up
  with blank tiles, **before the last one**, because the game finds the next free place by the map's highest number.
- In a `.SPF_`, the total of tiles cannot exceed the original's (or CyberLife's, if larger). `check` and `build` refuse
  it. Straight letters and a repeating background take fewer tiles.

Small B buttons (48 px) use "Sair": "Voltar" does not fit with the shadow. The banners and the names in the animations
are whole images (`translations/pt-BR/images/`), drawn with Adwaita Sans Black.
