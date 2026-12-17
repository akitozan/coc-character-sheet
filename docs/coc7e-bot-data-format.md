# CoC 7e character data for bots (`format: coc-investigator`, `system: coc7e`)

The 7e sheet's **Data บอท** button exports one JSON object per character (file name `<name>.bot.json`).
Every value is already calculated, so a bot never needs the 7e creation rules to read it.

- All keys are English `snake_case`. Text values (names, notes) may be Thai.
- Fields are always present. Missing values are `null` (never `""`).
- Numbers are integers. Dice expressions are strings like `"+1D4"`, `"1D10"`.
- Portrait images are not included.
- Check `format === "coc-investigator"` and `system === "coc7e"` before reading. `format_version` goes up if the layout ever changes.
- A full character is about 30–35 KB, more than Discord's 2,000-character message limit, so send it to the bot as a file attachment.

## Top level

| key | type | example |
|---|---|---|
| `format` / `system` / `format_version` | string / string / int | `"coc-investigator"` / `"coc7e"` / `1` |
| `exported_at` | ISO 8601 string | `"2026-12-16T02:55:00.000Z"` |
| `id` | string | stable per character, same across re-exports |
| `name`, `display_name`, `player`, `occupation`, `sex`, `residence`, `birthplace`, `doc_url` | string \| null | `occupation` is the name the player typed |
| `era` | `"1920s"` \| `"1890s"` \| `"modern"` | |
| `age` | int \| null | |

## Occupation (house rule of kaitzitt)

Occupation categories come from `data/occupations.json` in the sheet repo — a house rule of kaitzitt, not a reference for other tables.

```json
"occupation_detail": { "name": "นักสืบเอกชนประจำย่านเมืองเก่า", "category": "law", "category_name": "กฎหมายและการสืบสวน",
                       "formula_stats": ["EDU", "STR"], "points": 256 },
"occupation_skills": ["Spot Hidden", "Psychology", "Law", "Fast Talk", "Listen", "Persuade", "Stealth", "Library Use"]
```

- `category` is `null` when the player has not picked one (the sheet then uses EDU×4).
- `formula_stats` lists the stat used for each term of the chosen formula, in order. If the player has not chosen yet, the sheet uses the highest stat and reports that one.
- `occupation_skills` has up to 8 names and never includes Credit Rating (always an occupation skill) or Cthulhu Mythos.

## Creation record

```json
"creation": {
  "method": "pointbuy",
  "characteristics_before_age": { "STR": 55, "CON": 65, "SIZ": 65, "DEX": 45, "APP": 50, "INT": 70, "POW": 50, "EDU": 60 },
  "age_effects": { "edu_rolls": [ { "d100": 85, "improved": true, "d10": 8 }, { "d100": 10, "improved": false } ],
                   "deduct": { "STR": 5, "CON": 5, "APP": 10 } },
  "luck_rolls": [70]
}
```

- `method`: `"roll"` | `"roll_assign"` | `"quickfire"` | `"pointbuy"`.
- `characteristics` (below) are the final values: before-age − `deduct` + EDU gained from `edu_rolls`.
- `luck_rolls` has two values when the age rule "roll Luck twice" was used (ages 1–19). The player picks which one to use, so `characteristics.LUCK` may be either value. It is empty when the player typed Luck by hand.
- `age_effects.skip_app_deduction` is true when the player ticked "don't reduce APP for age". `age_effects.child` is true for ages 1–14, which use the 15–19 effects; the Keeper may lower values later.
- Age deductions always apply in full; a characteristic can drop as low as 1.
- `age` is the character's real age: a number, or text such as "ราว 300 ปี" (non-human characters). `body_age` is the age the rules use (1–89): the body-age field when filled, otherwise `age` when it is a number, otherwise null.

## Characteristics (7e scale, already ×5)

```json
"characteristics":       { "STR": 50, "DEX": 60, "INT": 70, "CON": 55, "APP": 45, "POW": 65, "SIZ": 60, "EDU": 75 },
"characteristic_levels": { "STR": { "regular": 50, "hard": 25, "extreme": 10 }, ... }
```

`hard` = value ÷ 2 and `extreme` = value ÷ 5, rounded down, as on the official sheet.

## Derived, current values and conditions

```json
"derived": { "hp_max": 11, "mp_max": 13, "san_start": 65, "san_max": 99, "luck_start": 55,
             "damage_bonus": "0", "build": "0", "move": 7, "dodge": 30,
             "credit_rating": 20, "credit_rating_range": { "min": 9, "max": 30 } },
"current":        { "hp": 11, "mp": 13, "san": 60, "luck": 45 },
"current_levels": { "san":  { "regular": 60, "hard": 30, "extreme": 12 },
                    "luck": { "regular": 45, "hard": 22, "extreme": 9 } },
"conditions": { "major_wound": false, "unconscious": false, "dying": false,
                "temporary_insanity": false, "indefinite_insanity": false },
"skill_points": { "occupation_formula": "EDU×4", "occupation_total": 300, "personal_total": 140 }
```

- `current` is what the player tracks during play. Use `current.san` and `current.luck` for SAN and Luck rolls.
- `build` and `damage_bonus` are strings because they can be `"−1"`, `"+1D4"`, etc. The minus sign is U+2212 `−`.
- `move` already includes the age penalty.
- `credit_rating_range` is `null` when no occupation preset is selected.

## Skills

**`skill_values`**: name → final % (regular). Every skill is listed under **every name it goes by**, so the bot can look up whichever word the player or scenario uses:

| id | names in `skill_values` (all → same value) |
|---|---|
| `spot` | `Spot Hidden`, `目星`, `สังเกต` |
| `stealth` | `Stealth`, `隠密`, `ลอบเร้น`, `ซ่อนตัว` |
| `fasttalk` | `Fast Talk`, `言いくるめ`, `พูดหว่านล้อม`, `หลอกล่อ` |
| `artcraft` (spec. Photography) | `Art/Craft (Photography)`, `芸術/製作 (Photography)`, `ศิลปะ/งานฝีมือ (Photography)`, `ศิลปะ/หัตถกรรม (Photography)` |

The names are: the bot-file spelling (e.g. `Electrical Repair`, `Language (Other): Italian`); the English name on the sheet; the Japanese (7版) name, taken from noelrune's skill list (names for the extra Fighting/Firearms specialties use common 7版 wording); the sheet's Thai name; and the Thai name from noelrune's list when it differs.
Shown English names always win: an alias never replaces another skill's English name. If two skills end up with the same English name, the second becomes `"Name #2"`.

**`skills`**: full detail, one object per skill, in sheet order.

| key | type | notes |
|---|---|---|
| `id` | string | stable id (`"spot"`, `"brawl"`, `"handgun"` …); skills the player added start with `c_` |
| `name` | string | Name spelled as in the bot's data files; specialty as `"Language (Other): Italian"` |
| `name_sheet` | string | Name as shown on the sheet, e.g. `"Elec. Repair"`, `"Language (Other) (Italian)"` |
| `name_th`, `name_ja` | string \| null | |
| `aliases` | string[] | every name above, `name` first |
| `specialty` | string \| null | for Art/Craft, Language, Pilot, Science, Survival |
| `value`, `half`, `fifth` | int | regular / hard / extreme |
| `base` | int | |
| `occupation_points`, `personal_points`, `improvement_points` | int | |
| `is_occupation_skill`, `improvement_check` | bool | |
| `category` | `"general"` \| `"combat"` \| `"firearm"` | |
| `custom` | bool | added from the sheet's "+ เพิ่มทักษะ" menu or typed by the player |

Matching tip: use `id` for built-in skills; for anything else, lower-case the input and look it up in `skill_values` (or in each skill's `aliases`).

## Weapons

```json
"weapons": [
  { "name": ".38 Revolver", "skill": "Firearms (Handgun)", "skill_id": "handgun",
    "skill_value": 60, "skill_half": 30, "skill_fifth": 12,
    "damage": "1D10", "damage_bonus": "0", "range": null,
    "attacks_per_round": "1", "ammo": null, "malfunction": null }
]
```

`damage` is what the player typed. Unarmed is usually `"1D3+DB"`; replace `DB` with `damage_bonus`.

## Description, money and backstory (free text)

```json
"personal_description": { "hair_eyes_skin", "height", "build", "clothing", "other" },
"money": { "spending_level", "cash", "assets" },
"backstory": { "story", "personal_description", "ideology_beliefs", "significant_people", "meaningful_locations",
               "treasured_possessions", "traits", "injuries_scars", "phobias_manias",
               "arcane_tomes_spells_artifacts", "encounters_with_strange_entities",
               "gear_possessions", "other_notes" }
```

## traits (optional rule)

`traits` is an empty list unless the player turned on the trait system (Japanese 6e supplement クトゥルフ2015, used as a house rule).
Each entry: `{ "id": "1-1" | null, "custom": false, "name", "detail", "effect", "drawback": true/false, "bonus_skill_points": 40 | null, "applied": "INT −5, CON +10" }`.
`id` is the 1D6-1D10 table entry; custom traits have `id: null` and `custom: true`. `bonus_skill_points` is the rolled 1D6×10 for (D) traits.
`characteristics` and skill values in the export already include trait effects; `effect` is the table text (6e numbers), `applied` is what the sheet actually changed on this edition.
