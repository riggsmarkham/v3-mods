"""Checks on the hand-written config.py: entries that change nothing, and mistakes. The generator
prints what they find as warnings."""

import config
from file_utils import name_to_code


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
