# CoC 6e character data for bots (`format: coc-investigator`, `system: coc6e`)

The sheet's **Data บอท** button exports one JSON object per character (file name `<name>.bot.json`).
Every value is already calculated, so a bot never needs to know the 6e rules to read it.

- All keys are English `snake_case`. Text values (names, notes) may be Thai.
- Fields are always present. Missing values are `null` (never `""`).
- Numbers are integers. Dice expressions are strings like `"+1D4"`, `"1D10"`.
- Portrait images are not included.
- Check `format === "coc-investigator"` and `system === "coc6e"` before reading. `format_version` will go up if the layout ever changes.

## Top level

| key | type | example |
|---|---|---|
| `format` | string | `"coc-investigator"` |
| `system` | string | `"coc6e"` |
| `format_version` | int | `1` |
| `exported_at` | ISO 8601 string | `"2026-12-02T11:04:01.661Z"` |
| `localization` | `"english"` \| `"japanese"` | which skill names the sheet was showing (see Skills) |
| `occupation_detail` | object | `{ "name", "category", "category_name", "formula_stats", "points" }` — occupation categories are a house rule of kaitzitt (`data/occupations.json`). In 6e, characteristics are ×5 before the formula, so EDU×4 = EDU×20 |
| `luck_upgradable` | bool | `true` when the scenario option "Luck can take skill points" is on; `derived.luck` then includes those points |
| `luck_points` | object \| null | `{ "occupation", "personal", "improvement" }` points put into Luck, or `null` when the option is off. Luck is not listed in `skills` |
| `id` | string | stable per character, same across re-exports |
| `name`, `player`, `occupation`, `sex`, `degrees`, `birthplace`, `mental_disorders` | string \| null | |
| `era` | `"1920s"` \| `"1890s"` \| `"modern"` | |
| `age` | int \| null | |

## Characteristics

```json
"characteristics":      { "STR": 12, "CON": 14, "POW": 13, "DEX": 11, "APP": 10, "SIZ": 15, "INT": 16, "EDU": 17 },
"characteristic_rolls": { "STR": 60, "CON": 70, ... }      // value ×5, the % used for characteristic rolls
```

## Derived and current values

```json
"derived": { "hp_max": 15, "mp_max": 13, "san_start": 65, "san_max": 99,
             "idea": 80, "luck": 65, "know": 85, "damage_bonus": "+1D4", "dodge": 52 },
"current": { "hp": 14, "mp": 13, "san": 59 }
```

`current` is what the player tracks during play. `idea`, `luck`, `know` are percentages.

## Skills

Two views of the same data:

**`skill_values`**: name → final %. Every skill is listed under **every name it goes by**, so the bot can look up whichever word the player or scenario uses:
```json
"skill_values": { "Spot Hidden": 84, "Sneak": 10, "Stealth": 10, "忍び歩き": 10, "ย่องเบา": 10,
                  "Other Language (Latin)": 51, "Language (Other) (Latin)": 51, "ほかの言語 (Latin)": 51, ... }
```
The names are: the name shown on the sheet; the 6e rulebook English name; the Japanese-localization English name; the Japanese (日本語版 6版) name; and both Thai names. Specialties are in brackets after each.
Shown names always win: an alias never replaces another skill's shown name. If two skills end up with the same shown name, the second becomes `"Name #2"`.

**`skills`**: full detail, one object per skill, in sheet order.

| key | type | notes |
|---|---|---|
| `id` | string | stable internal id, e.g. `"spot"`, `"otherlang"`, `"handgun"`; custom skills start with `c_` |
| `name` | string | English display name incl. specialty, in the active localization |
| `name_th` | string \| null | Thai name in the active localization (null for custom skills) |
| `name_ja` | string \| null | Japanese name, e.g. `"忍び歩き"` (null for custom skills) |
| `name_rulebook` | string \| null | English 6e rulebook name, e.g. `"Sneak"`, the same in both localizations |
| `aliases` | string[] | every name the skill goes by (all of them are keys in `skill_values`), `name` first |
| `specialty` | string \| null | for Art, Craft, Other/Own Language, Pilot |
| `value` | int | final % (base + all points) |
| `base` | int | |
| `occupation_points`, `personal_points`, `improvement_points` | int | |
| `is_occupation_skill` | bool | |
| `improvement_check` | bool | ticked for end-of-session improvement |
| `category` | `"general"` \| `"combat"` \| `"firearm"` | |
| `custom` | bool | added by the player |

Matching tip: match on `id` for built-in skills (never changes); match on lower-cased `name` for anything typed by a player.

**Localization.** The sheet has an English / Japanese Localization switch. It changes only names, never values:

| `id` | English (`localization: "english"`) | Japanese (`localization: "japanese"`) | `name_ja` |
|---|---|---|---|
| `sneak` | Sneak | Stealth | 忍び歩き |
| `conceal` | Conceal | Hide Object | 隠す |
| `nathist` | Natural History | Natural World | 博物学 |
| `bargain` | Bargain | Bargaining | 値切り |
| `fist` | Fist/Punch | Brawl (Fist) | こぶし（パンチ） |
| `otherlang` | Other Language | Language (Other) | ほかの言語 |

Because `skill_values` holds every name, lookups work the same whichever localization the player used. `id` is still the safest match for built-in skills.
The Japanese list also has two extra skills, `meteorology` (気象学) and `engineering` (工学), base 1%.

## Weapons

```json
"weapons": [
  { "name": ".38 Revolver", "skill": "Handgun", "skill_value": 60, "damage": "1D10",
    "damage_bonus": "+1D4", "range": null, "attacks_per_round": "1",
    "ammo": null, "malfunction": null, "hp": null }
]
```
`damage` is what the player typed. Unarmed attacks usually say `"1D3+db"`; replace `db` with `damage_bonus`.

## Money and notes (free text)

```json
"money": { "income", "cash", "savings", "property", "real_estate" },
"notes": { "description", "history", "family_and_friends", "possessions", "wounds",
           "insanity", "mythos_tomes", "spells", "artifacts", "entities_encountered" }
```

## Size

A full character is about 40 KB pretty-printed and 28 KB compact. That is above Discord's 2,000-character message limit, so send it to the bot as a file attachment.

## traits (optional rule)

`traits` is an empty list unless the player turned on the trait system (Japanese 6e supplement クトゥルフ2015, used as a house rule).
Each entry: `{ "id": "1-1" | null, "custom": false, "name", "detail", "effect", "drawback": true/false, "bonus_skill_points": 40 | null, "applied": "INT −5, CON +10" }`.
`id` is the 1D6-1D10 table entry; custom traits have `id: null` and `custom: true`. `bonus_skill_points` is the rolled 1D6×10 for (D) traits.
`characteristics` and skill values in the export already include trait effects; `effect` is the table text (6e numbers), `applied` is what the sheet actually changed on this edition.
