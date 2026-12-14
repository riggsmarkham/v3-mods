# Diaspora culture generator

Generates the Diaspora Cultures mod's cultures and assignment scripts from the installed game.

```
python diaspora-cultures-generation/culture_creator.py [--game-dir PATH]
```

Run it from the repository root after each game update. It reads the game's own files (cultures,
heritage traits, country definitions, strategic regions, the homelands in the state history,
ethnicities, English localization), so nothing from the game is copied into this repository.
Without `--game-dir` it looks in the usual Steam folders listed in `config.py`.

It rewrites these files in `diaspora-cultures/`:

- `common/cultures/diaspora_cultures.txt`: one culture per culture set and heritage group
- `common/discrimination_traits/diaspora_heritages.txt`: a `heritage_<group>_diaspora` trait per group
- `common/modifier_type_definitions/` and `common/static_modifiers/`: the per-culture modifiers vanilla defines for every culture
- `common/scripted_effects/diaspora_assignment_effect.txt`: which culture each country uses for each group
- `common/scripted_effects/diaspora_group_effects.txt`, `common/scripted_triggers/diaspora_group_triggers.txt`, `common/script_values/diaspora_group_values.txt`: per-group dispatch
- `localization/english/diaspora_cultures_l_english.yml`
- `localization/<language>/diaspora_cultures_l_<language>.yml`: the same names in the game's other ten languages, built from the game's own translations (see `translations.py`)

The hand-written logic is in `diaspora_effects.txt`, `diaspora_triggers.txt`, `diaspora_values.txt`,
`diaspora_on_actions.txt`, `common/defines/diaspora_defines.txt`, and the event's text in
`localization/<language>/diaspora_events_l_<language>.yml` for each language.

Then check the result against the game:

```
python diaspora-cultures-generation/validate_mod.py [--game-dir PATH]
```

It checks that every file parses and that everything the mod refers to exists. It can't run the
game's script, so look in the game's `error.log` for anything mentioning `diaspora` as well.

## How countries get their diaspora cultures

Countries are grouped into culture sets, and each set has one diaspora culture per heritage
group, named after the set (East Asian-American). A country's set is decided by its primary
cultures:

1. If they all belong to one nation, the nation's set. Nations are the game's formable
   countries whose cultures share a language and a heritage (Germany, Italy, the USA...), plus
   the culture lists in `config.NATIONS` (Chinese, Ethiopian, Brazilian...).
2. Otherwise, with one culture, that culture's set.
3. With several, the set of the first-listed culture's nation, or of that culture, if there is
   one; formable countries and those in `config.OWN_SETS` get a set named after themselves
   instead.

`config.ADDITIONAL_ASSIGNMENTS` overrides this for the few countries it gets wrong. A country
then gets no diaspora culture for its own heritage groups or for groups native to its
capital's strategic region (worked out from the homelands). Sets built on a Latin American
culture use the vanilla diaspora culture that speaks their language (Afro-Caribeño for Spanish
America), and `config.EXCEPTIONS` adjusts the rest. Cultures with a heritage in
`config.UNASSIMILATED_HERITAGES` (the Jewish diasporas, and the Halloween event's Promethean
culture) never join a diaspora culture, and a heritage group made up only of them gets none.

The generator stops on mistakes in `config.py`, such as names the game doesn't have, and warns
about entries that change nothing.

## Files

- `culture_creator.py`: entry point
- `config.py`: hand-curated nations, sets, assignments and exceptions
- `culture_set.py`: building culture sets and their cultures
- `checks.py`: checks on `config.py`, for entries that change nothing and for mistakes
- `culture.py`, `country.py`, `heritage.py`: game data models
- `writers.py`: text of each generated file
- `translations.py`: how the culture and heritage names are put together in each language
- `pdx_parser.py`: parser for Paradox script files
- `validate_mod.py`: static checks of the generated mod against the game
- `workshop_description.txt`: the Steam Workshop description, in Steam's BBCode
