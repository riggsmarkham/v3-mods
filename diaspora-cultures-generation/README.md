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

The hand-written logic is in `diaspora_effects.txt`, `diaspora_triggers.txt`, `diaspora_values.txt`,
`diaspora_on_actions.txt` and `common/defines/diaspora_defines.txt`.

## Files

- `culture_creator.py`: entry point
- `config.py`: hand-curated sets, assignments and exceptions
- `culture_set.py`: building culture sets and their cultures
- `culture.py`, `country.py`, `heritage.py`: game data models
- `writers.py`: text of each generated file
- `pdx_parser.py`: parser for Paradox script files
