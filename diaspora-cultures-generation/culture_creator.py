"""Generates the Diaspora Cultures mod's culture definitions and assignment scripts
from the installed game's files.

Usage (from the repository root):
    python diaspora-cultures-generation/culture_creator.py [--game-dir PATH]

PATH is the game's `game` folder, the one that holds `common` and `localization`.
"""

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import config
import translations
import writers
import pdx_parser
from country import get_countries
from culture import get_cultures
from checks import (config_errors, output_problems, redundant_exceptions, unused_config, unused_exceptions,
                    unused_hand_placements)
from culture_set import Nation, get_nations, get_culture_sets, add_exceptions
from file_utils import load_localization, write_text
from heritage import get_heritage_traits, get_heritage_groups

REPO_ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = REPO_ROOT / 'diaspora-cultures'

warnings = []


def warn(message):
    warnings.append(message)


def find_game_dir(argument):
    candidates = [argument] if argument else config.DEFAULT_GAME_DIRS
    for candidate in candidates:
        path = Path(candidate).expanduser()
        if (path / 'common' / 'cultures').is_dir():
            return path
    sys.exit("Couldn't find the game. Pass --game-dir with the path to Victoria 3's `game` folder.")


def copy_localization(mod_dir, skip):
    """Copy the English localization files of the mod that have no translation (all but those
    named in skip) to the other languages. The game shows a missing key as the key itself, so
    without a copy players of those languages would see the key instead of the text."""
    for path in sorted((mod_dir / 'localization' / 'english').glob('*_l_english.yml')):
        if path.name in skip:
            continue
        lines = path.read_text(encoding='utf-8-sig').splitlines()
        assert lines[0].strip() == 'l_english:', path
        for language in translations.LANGUAGES:
            text = '\n'.join([f"l_{language}:",
                              f" # Copied from localization/english/{path.name} by culture_creator.py,",
                              f" # until there's a translation. Edit the English file, not this one."]
                             + lines[1:]) + '\n'
            write_text(mod_dir / 'localization' / language / path.name.replace('_l_english', f'_l_{language}'), text)


def get_strategic_regions(game_dir):
    """Map each state region to its strategic region."""
    regions = {}
    for path in sorted((game_dir / 'common' / 'strategic_regions').glob('*.txt')):
        for region, _, block in pdx_parser.parse_file(path).pairs():
            if isinstance(block, pdx_parser.Block):
                for state in block.get_list('states'):
                    regions[state] = region
    return regions


def get_homelands(game_dir):
    """Map each state region to the cultures that have a homeland there at game start."""
    homelands = defaultdict(set)
    for path in sorted((game_dir / 'common' / 'history' / 'states').glob('*.txt')):
        for _, _, top in pdx_parser.parse_file(path).pairs():
            if not isinstance(top, pdx_parser.Block):
                continue
            for key, _, block in top.pairs():
                if isinstance(block, pdx_parser.Block) and key.startswith('s:'):
                    for culture in block.get_all('add_homeland'):
                        homelands[key[2:]].add(culture.removeprefix('cu:'))
    return homelands


def get_formables(game_dir):
    """Map each formable country's tag to whether it is a major formation (Germany, Italy...)."""
    formables = {}
    for path in sorted((game_dir / 'common' / 'country_formation').glob('*.txt')):
        for tag, _, block in pdx_parser.parse_file(path).pairs():
            if isinstance(block, pdx_parser.Block):
                formables[tag] = block.get('is_major_formation') == 'yes'
    return formables


def formable_nations(all_countries, cultures, formables):
    """The formable countries that unite one nation rather than several: those whose cultures
    share a language and a heritage (Germany, Italy, Scandinavia, the USA; not Yugoslavia,
    Iberia or India), unless config.NOT_NATIONS says otherwise."""
    nations = []
    for tag, major in sorted(formables.items()):
        country = all_countries.get(tag)
        if not country or len(country.cultures) < 2 or tag in config.NOT_NATIONS:
            continue
        members = [cultures[code] for code in country.cultures]
        if len({c.language for c in members}) == 1 and len({c.heritage for c in members}) == 1:
            nations.append(Nation(country.adj, country.cultures, major, f'{tag}_ADJ'))
    return nations


def vanilla_diaspora_exceptions(culture_sets, cultures, groups):
    """Set-wide exceptions for the sets built on a culture with a heritage in
    config.VANILLA_DIASPORA_SET_HERITAGES: for each heritage group, the vanilla culture with the
    group's diaspora heritage that speaks the set's language (afro_caribeno for the Mexican set)."""
    exceptions = []
    for culture_set in sorted(culture_sets, key=lambda s: s.code):
        source = culture_set.source_culture
        if source.heritage not in config.VANILLA_DIASPORA_SET_HERITAGES:
            continue
        for group in groups:
            matches = sorted(c.code for c in cultures.values()
                             if c.heritage == group.diaspora_heritage and c.language == source.language)
            if len(matches) == 1:
                exceptions.append((culture_set.code, group.suffix, matches[0]))
            elif matches:
                warn(f"set {culture_set.code} could use any of {matches} for {group.suffix}; using none")
    return exceptions


def native_groups_by_region(homelands, cultures, strategic_regions):
    """Map each strategic region to the heritage groups native to it: the groups of the
    cultures with a homeland there, leaving out homelands that settlers founded."""
    native = defaultdict(set)
    for state, culture_codes in homelands.items():
        region = strategic_regions.get(state)
        for code in culture_codes:
            culture = cultures.get(code)
            if (culture and culture.group and culture.heritage not in config.MIGRANT_HERITAGES
                    and region not in config.SETTLER_HOMELANDS.get(code, ())):
                native[region].add(culture.group[len('heritage_group_'):])
    return native


def excluded_groups_by_tag(countries, cultures, strategic_regions, native_groups, culture_sets):
    """Groups a country never needs a diaspora culture for: its own primary cultures'
    groups, and groups native to the strategic region of its capital, whose people
    there are a local minority rather than immigrants. An exception naming an existing
    culture for a native group (haratin in the Maghreb) still applies."""
    chosen = {(tag, group) for s in culture_sets for group, by_tag in s.exceptions.items()
              for tag, culture_code in by_tag.items() if culture_code}
    excluded = {}
    for country in countries:
        groups = {cultures[c].group[len('heritage_group_'):] for c in country.cultures}
        native = native_groups.get(strategic_regions.get(country.capital), set())
        groups |= {group for group in native if (country.code, group) not in chosen}
        excluded[country.code] = groups
    return excluded


def primary_culture_fallback(culture_sets, countries, cultures, nations, excluded_groups):
    """For countries the tag list doesn't know (released, formed or dynamic countries),
    pick a set from their primary cultures: the set of the culture's nation, as for any other
    country, or else the set most countries with that culture use, ties going to the set
    built on that culture (afro_antillean: Haitian, not Louisianian)."""
    tag_to_set = {tag: s for s in culture_sets for tag in s.countries}
    votes = defaultdict(Counter)
    for country in countries:
        if country.code in tag_to_set:
            for culture_code in country.cultures:
                votes[culture_code][tag_to_set[country.code].code] += 1
    by_code = {s.code: s for s in culture_sets}
    nation_sets = {}
    for nation in nations:  # in the order they're tried, so the first one wins
        if nation.code in by_code:
            for culture_code in nation.cultures:
                nation_sets.setdefault(culture_code, by_code[nation.code])
    fallback = []
    for culture_code in sorted(set(votes) | set(nation_sets)):
        if culture_code in nation_sets:
            culture_set = nation_sets[culture_code]
        else:
            counts = votes[culture_code]
            culture_set = by_code[max(counts, key=lambda code: (
                counts[code], by_code[code].source_culture.code == culture_code, code == culture_code, code))]
        own_group = cultures[culture_code].group[len('heritage_group_'):]
        assignment = {suffix: value for suffix, value in culture_set.fallback_assignment(excluded_groups).items()
                      if suffix != own_group}
        fallback.append((culture_code, culture_set, assignment))
    return fallback


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--game-dir', help="Victoria 3's `game` folder")
    args = parser.parse_args()
    game_dir = find_game_dir(args.game_dir)
    print(f"Reading the game from {game_dir}")

    localization = load_localization(game_dir / 'localization' / 'english',
                                     priority_files=('cultures_l_english.yml', 'countries_l_english.yml'))
    heritage_traits = get_heritage_traits(game_dir / 'common' / 'discrimination_traits')
    cultures = get_cultures(game_dir / 'common' / 'cultures', localization, heritage_traits)
    groups = get_heritage_groups(cultures, localization, config)
    group_suffixes = {g.suffix for g in groups}

    all_countries = get_countries(game_dir / 'common' / 'country_definitions', localization)
    countries = [c for c in all_countries.values()
                 if not c.is_dynamic and c.cultures
                 and c.country_type not in config.EXCLUDED_COUNTRY_TYPES
                 and all(cultures[cu].group in {g.code for g in groups} for cu in c.cultures)]
    strategic_regions = get_strategic_regions(game_dir)
    for country in countries:
        if country.capital and country.capital not in strategic_regions:
            warn(f"{country.code}'s capital {country.capital} is in no strategic region")
    errors = list(config_errors(cultures, heritage_traits, group_suffixes, all_countries,
                                set(strategic_regions.values())))
    if errors:
        sys.exit("Mistakes in config.py:\n  " + "\n  ".join(errors))
    homelands = get_homelands(game_dir)

    ethnicities = set()
    for path in (game_dir / 'common' / 'ethnicities').glob('*.txt'):
        ethnicities.update(key for key, _, value in pdx_parser.parse_file(path).pairs()
                           if isinstance(value, pdx_parser.Block))
    for group in groups:
        if group.ethnicity not in ethnicities:
            raise ValueError(f"Ethnicity {group.ethnicity} for {group.suffix} doesn't exist")

    formables = get_formables(game_dir)
    for message in unused_config(all_countries, countries, cultures, formables, homelands, strategic_regions):
        warn(message)
    nations = get_nations(config.NATIONS, formable_nations(all_countries, cultures, formables), localization,
                          all_countries)
    culture_sets = get_culture_sets(countries, cultures, nations, formables, config, warn)
    rule_sets = get_culture_sets(countries, cultures, nations, formables, config, lambda message: None,
                                 hand_made=False)
    for message in unused_hand_placements(culture_sets, rule_sets, all_countries):
        warn(message)
    automatic_exceptions = vanilla_diaspora_exceptions(culture_sets, cultures, groups)
    for message in redundant_exceptions(config.EXCEPTIONS, automatic_exceptions):
        warn(message)
    add_exceptions(culture_sets, config.EXCEPTIONS + automatic_exceptions, group_suffixes, warn)

    native_groups = native_groups_by_region(homelands, cultures, strategic_regions)
    excluded = excluded_groups_by_tag(countries, cultures, strategic_regions, native_groups, culture_sets)
    for message in unused_exceptions(culture_sets, config.EXCEPTIONS, excluded):
        warn(message)
    for culture_set in culture_sets:
        culture_set.create_cultures(groups, excluded)
    for message in output_problems(culture_sets, all_countries, cultures):
        warn(message)
    generated = [c for s in culture_sets for c in s.cultures.values()]
    clashes = sorted(c.code for c in generated if c.code in cultures)
    if clashes:
        raise ValueError(f"Generated culture codes clash with vanilla cultures: {clashes}")

    new_heritages = {g.diaspora_heritage: f"{g.name} Diaspora"
                     for g in groups if g.diaspora_heritage not in heritage_traits}
    fallback = primary_culture_fallback(culture_sets, countries, cultures, nations, excluded)

    outputs = {
        'common/cultures/diaspora_cultures.txt': writers.cultures_file(culture_sets),
        'common/discrimination_traits/diaspora_heritages.txt': writers.heritage_traits_file(groups, new_heritages),
        'common/modifier_type_definitions/diaspora_culture_modifier_types.txt': writers.modifier_types_file(culture_sets),
        'common/static_modifiers/diaspora_culture_modifiers.txt': writers.static_modifiers_file(culture_sets),
        'common/scripted_effects/diaspora_assignment_effect.txt': writers.assignment_effect_file(culture_sets, excluded, fallback),
        'common/scripted_effects/diaspora_group_effects.txt': writers.group_effects_file(groups),
        'common/scripted_triggers/diaspora_group_triggers.txt': writers.group_triggers_file(groups, config.UNASSIMILATED_HERITAGES),
        'common/script_values/diaspora_group_values.txt': writers.group_values_file(groups),
        'localization/english/diaspora_cultures_l_english.yml':
            writers.localization_file('english', culture_sets, new_heritages),
    }
    groups_by_suffix = {g.suffix: g for g in groups}
    for language in translations.LANGUAGES:
        translator = translations.Translator(game_dir, language, localization, all_countries)
        heritage_names = {g.diaspora_heritage: translator.heritage_name(g) for g in groups
                          if g.diaspora_heritage in new_heritages}
        culture_names = {culture.code: translator.culture_name(culture_set, groups_by_suffix[suffix])
                         for culture_set in culture_sets for suffix, culture in culture_set.cultures.items()}
        translator.disambiguate(culture_names, {culture.code: culture_set for culture_set in culture_sets
                                                for culture in culture_set.cultures.values()})
        duplicated = len(culture_names) - len(set(culture_names.values()))
        if duplicated:
            warn(f"{language}: {duplicated} diaspora cultures share a name with another")
        outputs[f'localization/{language}/diaspora_cultures_l_{language}.yml'] = writers.localization_file(
            language, culture_sets, heritage_names, culture_names)
        if translator.untranslated:
            warn(f"{language}: the game has no translation for {len(translator.untranslated)} names, "
                 f"such as {sorted(translator.untranslated)[0]}; the English stands in")
    for relative_path, text in outputs.items():
        write_text(MOD_DIR / relative_path, text)
    copy_localization(MOD_DIR, skip={'diaspora_cultures_l_english.yml'})

    print(f"{len(culture_sets)} culture sets, {len(generated)} diaspora cultures, "
          f"{len(groups)} heritage groups, {len(new_heritages)} new heritage traits")
    for group in groups:
        print(f"  {group.suffix}: {group.name}, {group.diaspora_heritage}, ethnicity {group.ethnicity}")
    for message in warnings:
        print(f"warning: {message}")


if __name__ == '__main__':
    main()
