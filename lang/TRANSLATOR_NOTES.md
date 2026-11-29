# 赤焰远征 — translator brief

Source: `lang/zh-Hans.json` (827 keys, Simplified Chinese). Output: `lang/<code>.json`, a flat `{"key": "translation"}` object containing **every** key from zh-Hans.json, UTF-8, `ensure_ascii=False`, indent 1.

## The game
An original single-player idle loot RPG with a dense dark-gold panel UI, in the style of classic MMO idle games. It has 3 classes, 10 maps, auto-hunting, bosses, an endless tower ("corridor"), a PvP-style arena against **AI-simulated** players, cart escort and robbing, guilds, and a daily city siege. **Every other character is an AI/NPC**, and the UI says so honestly: keep the "AI" tags.

## Hard rules
1. Keep the placeholders `{0}`, `{1}` and `{2}` exactly. Reorder them freely to suit the grammar.
2. Keys `sign.0`…`sign.6` contain a literal `\n` (JSON newline) between two short lines. Keep exactly one newline.
3. Keep the prefix `AI·` in `ai.name` (format `AI·{0}`), and keep "AI" wherever the source says AI.
4. Never use these Legend of Mir IP names, in any language: Sabak, Zuma, Woma, Bichi, Mengzhong, Mafa, Dragon Slayer, "Legend"/"传奇" as a franchise word. The city siege target is `city.name` (烽火城, "Beacon-Fire City"); translate it as an original name (en "Beaconfire Keep").
5. **Concise.** Text sits in small buttons (~80–100 px), nav tabs (~64 px at 14 px font), and narrow columns. The UI auto-shrinks the font, but avoid making strings much longer than needed. Prefer short game-UI wording ("Claim", "Sweep", "Lv. {0}") and standard abbreviations where natural (ATK, DEF, M.DEF, HP, Lv.).
6. Bracketed log prefixes like 【提示】【信息】【掉落】【战斗】【播报】【系统】【押运】【行会】【竞技】【攻城】【寻宝】【世界首领】: translate them with square brackets, e.g. `[Info]`, `[Drop]`, `[Battle]`, `[News]`, `[System]`, `[Escort]`, `[Guild]`, `[Arena]`, `[Siege]`, `[Treasure]`, `[World Boss]`. In ja, ko and zh-Hant you may keep 【】.
7. 「」 quotes: use the language's normal quotes (en “ ”, de „ “, fr « », ru « », pl „ ”, ja/zh-Hant 「」, ko ‘ ’ or 「」).
8. No Chinese characters at all in non-CJK languages, including the full-width punctuation ，。：（）！ and the ellipsis ……. Use the target language's own punctuation.

## Key families (what they are)
- `cls.*` class names: 武者 melee/ATK, 术士 caster/Magic, 符师 talisman-summoner (uses the Taoism-type stat 道术). Use original-sounding names, not literally "Warrior/Mage/Taoist" (en suggestion: Blademaster / Arcanist / Talismancer). `clsstat.*` are the three main-stat names: Attack / Magic / Spirit (道术).
- `map.*` and `mapdesc.*`: 10 maps. `mon.*`: 40 monsters (every 4th is a map boss; `mon.boss` = "Boss·{0}"). `lair.*`: 8 lair bosses. `wb.name` = world boss "Calamity Behemoth".
- `tier.*` are 10 equipment material tiers, used as adjectives before the item noun. `weapon.*`, `armor.*` and `slotnoun.*` are item nouns; `slotnoun.0` does not exist. `item.name` is the format "{0}{1}" = tier + noun. Pick an order and spacing natural for your language, e.g. en "{0} {1}" → "Bronze Blade"; fr "{1} {0}" or "{1} de {0}" with tier words that fit.
- `slot.*`: 12 equipment slot names (left/right bracer, left/right ring); `slot.bracer` and `slot.ring` are the short forms.
- `rar.*`: 6 rarities, Common, Uncommon, Rare, Epic, Legendary, Mythic (普通 优秀 精良 史诗 传说 神话).
- `skill.*` / `skilldesc.*`: 12 skills, 4 per class.
- `gem.*` (4 gem names), `gemstat.*`, `title.*` and `titlecond.*` (14 titles), `ach.*` (30 achievements).
- `namea.*` / `nameb.*`: syllables that are **concatenated without a space** to build AI player names: namea[i] + nameb[j], e.g. 夜+影.
  - Latin, Cyrillic and similar scripts: make namea a Capitalized prefix and nameb a lowercase suffix, so the pair reads as a fantasy handle ("Night"+"shade" → "Nightshade", "Frost"+"song"). Keep each 2–6 letters, and keep the combined name pronounceable.
  - ja/ko/zh-Hant/th: one or two native characters or syllables each.
- `guild.*` are 6 AI guild names (short), and `guild.own` = "{0}'s Alliance".
- Currencies:
  - 金币 Gold
  - 元宝 Ingots (premium-looking, but earned only in game)
  - 强化石 Enhancement Stones
  - 黑铁 Black Iron
  - 技能残页 Skill Pages
  - 修为 Cultivation (an XP-like resource)
  - 荣誉 Honor
  - 贡献 Contribution
  - 寻宝钥匙 Treasure Key
- Systems:
  - 转生 Rebirth (N 转 = "Rebirth N"; `req.rblv` "{0} 转 {1} 级" = "R{0} Lv.{1}")
  - 内功 Inner Power (levels called 重 = "Tier/Stage")
  - 无尽回廊 Endless Corridor
  - 英灵塔 Tower of Heroes
  - 竞技场 Arena
  - 押运 Escort; 劫镖 Rob a cart
  - 首领巢穴 Boss Lair
  - 世界首领 World Boss
  - 铁匠铺 Forge: 强化 Enhance, 升阶 Upgrade, 洗炼 Reforge
  - 系数 = item "Quality %"; 物等 = item level (iLv)
- `nav.*`, `nav2.*` and `navb.*` are navigation buttons: **very short** (1–2 words).
- `dur.*` are durations ("{0}秒" → "{0}s", "{0}分{1}秒" → "{0}m {1}s", "{0}小时{1}分" → "{0}h {1}m").
- `boss.*` is the fake spreadsheet shown by the boss key ("Q4 Budget Summary.xlsx", "Item {0}", "Ready").
- `game.title` = 赤焰远征 → an original title (en "Crimson Expedition"). Keep it short.
- `lang.*` are the language-picker strings.

## Glossary
Also write `lang/glossary/<code>.md` with a table: Chinese | your term, covering classes, main stats, the 10 maps, the 10 map bosses, 8 lair bosses, world boss, city, 6 guilds, currencies, rarities, 10 tiers, the 12 skills, the 4 gems, the system names listed above, and the game title.

## Verify (run from /Users/qq/Desktop/game/legend)
```
python3 ../tools/lang.py check client/src          # your language must show missing 0, placeholder 0
python3 ../common/platform/tools/loc.py check lang --base zh-Hans --langs <code>
```
Fix anything those report for your language. Edit only your own `lang/<code>.json` and `lang/glossary/<code>.md`; no other files.
