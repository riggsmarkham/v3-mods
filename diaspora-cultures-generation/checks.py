"""Checks on the hand-written config.py: entries that change nothing, and mistakes. The generator
stops on errors and prints warnings."""

from collections import Counter

import config
from file_utils import name_to_code


def config_errors(cultures, heritage_traits, group_suffixes, all_countries, region_names):
    """Names in config.py that the game doesn't have, and entries listed twice: each would
    quietly do nothing, or the wrong thing. Yields what to report."""
    def unknown_cultures(codes, where):
        return [f"{where}: no culture {code}" for code in codes if code not in cultures]

    def unknown_tags(tags, where):
        return [f"{where}: no country {tag}" for tag in tags if tag not in all_countries]

    for name, codes in config.NATIONS.items():
        yield from unknown_cultures(codes, f"NATIONS {name}")
    for name, code in config.ADDITIONAL_CULTURE_SETS.items():
        yield from unknown_cultures([code], f"ADDITIONAL_CULTURE_SETS {name}")
    for code, regions in config.SETTLER_HOMELANDS.items():
        yield from unknown_cultures([code], "SETTLER_HOMELANDS")
        yield from (f"SETTLER_HOMELANDS {code}: no strategic region {r}" for r in regions if r not in region_names)
    for target, group, code in config.EXCEPTIONS:
        if code:
            yield from unknown_cultures([code], f"EXCEPTIONS {target} {group}")
        if isinstance(target, list):
            yield from unknown_tags(target, f"EXCEPTIONS {group}")
    for name, heritages in (('MIGRANT_HERITAGES', config.MIGRANT_HERITAGES),
                            ('NAME_POOL_EXCLUDED_HERITAGES', config.NAME_POOL_EXCLUDED_HERITAGES),
                            ('VANILLA_DIASPORA_SET_HERITAGES', config.VANILLA_DIASPORA_SET_HERITAGES),
                            ('UNASSIMILATED_HERITAGES', config.UNASSIMILATED_HERITAGES),
                            ('DIASPORA_HERITAGES', config.DIASPORA_HERITAGES.values())):
        yield from (f"{name}: no heritage trait {h}" for h in sorted(heritages) if h not in heritage_traits)
    for name, groups in (('DIASPORA_HERITAGES', config.DIASPORA_HERITAGES),
                         ('ETHNICITY_OVERRIDES', config.ETHNICITY_OVERRIDES)):
        yield from (f"{name}: no heritage group {g}" for g in groups if g not in group_suffixes)
    yield from unknown_tags(sorted(config.NOT_NATIONS), "NOT_NATIONS")
    yield from unknown_tags(sorted(config.OWN_SETS), "OWN_SETS")
    for code, tags in config.ADDITIONAL_ASSIGNMENTS.items():
        yield from unknown_tags(tags, f"ADDITIONAL_ASSIGNMENTS {code}")

    in_nations = Counter(code for codes in config.NATIONS.values() for code in codes)
    yield from (f"NATIONS: {code} is in {n} nations" for code, n in sorted(in_nations.items()) if n > 1)
    assigned = Counter(tag for tags in config.ADDITIONAL_ASSIGNMENTS.values() for tag in tags)
    yield from (f"ADDITIONAL_ASSIGNMENTS: {tag} is assigned {n} times" for tag, n in sorted(assigned.items()) if n > 1)


def unused_config(all_countries, countries, cultures, formables, homelands, strategic_regions):
    """NOT_NATIONS, OWN_SETS and SETTLER_HOMELANDS entries that change nothing. Yields what to
    warn about."""
    for tag in sorted(config.NOT_NATIONS):
        country = all_countries.get(tag)
        if country and (tag not in formables or len(country.cultures) < 2
                        or len({cultures[c].language for c in country.cultures}) > 1
                        or len({cultures[c].heritage for c in country.cultures}) > 1):
            yield f"NOT_NATIONS {tag} is no nation anyway: not a formable with one language and heritage"
    tags = {country.code for country in countries}
    for tag in sorted(config.OWN_SETS):
        country = all_countries.get(tag)
        if country and (tag not in tags or len(country.cultures) < 2 or tag in formables):
            yield f"OWN_SETS {tag} changes nothing: it gets a set of its own anyway, or none at all"
    for code, regions in config.SETTLER_HOMELANDS.items():
        for region in regions:
            if not any(strategic_regions.get(state) == region and code in codes for state, codes in homelands.items()):
                yield f"SETTLER_HOMELANDS {code} has no homeland in {region}"


def output_problems(culture_sets, all_countries, cultures):
    """Generated sets and cultures that look wrong. Yields what to warn about."""
    in_sets = Counter(tag for s in culture_sets for tag in s.countries)
    yield from (f"{tag} is in {n} culture sets" for tag, n in sorted(in_sets.items()) if n > 1)
    names = Counter(c.name for s in culture_sets for c in s.cultures.values())
    yield from (f"{n} diaspora cultures are called {name}" for name, n in sorted(names.items()) if n > 1)
    for s in sorted(culture_sets, key=lambda s: s.code):
        if not any(s.source_culture.code in all_countries[tag].cultures for tag in s.countries):
            yield f"set {s.code} is based on {s.source_culture.code}, which none of its countries has"
        for group, by_tag in sorted(s.exceptions.items()):
            for tag, code in sorted(by_tag.items()):
                if code and cultures[code].group != f'heritage_group_{group}':
                    yield f"exception gives {tag} {code} for {group}, but {code} is {cultures[code].group}"


def unused_exceptions(culture_sets, exceptions, excluded_groups):
    """Exceptions that change nothing, because the group is already excluded for the
    country (its own group, or one native to its capital's region). Yields what to warn about."""
    by_code = {s.code: s for s in culture_sets}
    for target, group, _ in exceptions:
        if isinstance(target, list):
            for tag in target:
                if group in excluded_groups.get(tag, ()):
                    yield f"exception for {tag} ({group}) never applies: the group is excluded there anyway"
        elif target in by_code and all(group in excluded_groups[tag] for tag in by_code[target].countries):
            yield f"exception for set {target} ({group}) never applies: the group is excluded in all its countries"


def redundant_exceptions(exceptions, automatic_exceptions):
    """Exceptions that give a set the vanilla diaspora culture it gets anyway (see
    config.VANILLA_DIASPORA_SET_HERITAGES). Yields what to warn about."""
    automatic = set(automatic_exceptions)
    for target, group, culture_code in exceptions:
        if not isinstance(target, list) and (target, group, culture_code) in automatic:
            yield f"exception giving set {target} {culture_code} for {group} is what the rules do anyway"


def unused_hand_placements(culture_sets, rule_sets):
    """Hand-made sets and assignments that change nothing: the rules make them anyway, or
    they're for countries that get no diaspora cultures. Yields what to warn about."""
    by_rule = {tag: s for s in rule_sets for tag in s.countries}
    by_code = {s.code: s for s in culture_sets}
    for code, tags in config.ADDITIONAL_ASSIGNMENTS.items():
        same = [tag for tag in tags if tag in by_rule and by_rule[tag].code == code]
        if same:
            yield f"assignment to {code} of {' '.join(same)} is what the rules do anyway"
        absent = [tag for tag in tags if tag not in by_rule]
        if absent:
            yield (f"assignment to {code} of {' '.join(absent)} never applies: no such country, "
                   f"or one that gets no diaspora cultures")
    rule_by_code = {s.code: s for s in rule_sets}
    for name, culture_code in config.ADDITIONAL_CULTURE_SETS.items():
        rule_set, actual = rule_by_code.get(name_to_code(name)), by_code.get(name_to_code(name))
        if not actual:
            yield f"additional set {name} has no countries"
        elif (rule_set and rule_set.name == name and rule_set.source_culture.code == culture_code
                and set(rule_set.countries) == set(actual.countries)):
            yield f"additional set {name} is what the rules make anyway"
