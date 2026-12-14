import random
from collections import Counter, defaultdict

from culture import Culture
from file_utils import name_to_code


class CultureSet:
    """A national identity (American, Japanese, ...) and the diaspora cultures that
    immigrants of each other heritage group assimilate into in its countries."""

    def __init__(self, name, code, source_culture, name_key=None):
        self.name = name
        self.code = code
        self.name_key = name_key  # the game's localization key for the name, to translate it
        self.source_culture = source_culture
        self.countries = []
        self.exceptions = {}    # group suffix -> {tag: culture code or None}
        self.cultures = {}      # group suffix -> generated Culture

    def __repr__(self):
        return self.code

    def create_cultures(self, groups, excluded_groups):
        """Create one diaspora culture per heritage group that at least one of the
        set's countries can use. excluded_groups maps tag -> groups it never uses."""
        for group in groups:
            if group.code == self.source_culture.group:
                continue
            excepted = self.exceptions.get(group.suffix, {})
            valid_countries = [tag for tag in self.countries
                               if tag not in excepted and group.suffix not in excluded_groups[tag]]
            if not valid_countries:
                continue
            source = self.source_culture
            culture = Culture(f'{self.code}_{group.suffix}')
            culture.name = f'{group.name}-{self.name}'
            rng = random.Random(culture.code)
            culture.color = ('hsv', [f'{rng.random():.2f}' for _ in range(3)])
            culture.religion = source.religion
            culture.heritage = group.diaspora_heritage
            culture.group = group.code
            culture.language = source.language
            culture.traditions = list(source.traditions)
            culture.obsessions = list(source.obsessions)
            culture.taboos = list(source.taboos)
            culture.name_format = source.name_format
            for key in ('male_common_first_names', 'female_common_first_names', 'common_last_names'):
                culture.names[key] = mix_names(group.names[key], source.names[key],
                                               random.Random(culture.code + key))
            culture.ethnicities = [('1', group.ethnicity)]
            culture.graphics = source.graphics
            culture.tags = valid_countries
            self.cultures[group.suffix] = culture

    def assignment(self, tag, excluded_groups):
        """The diaspora culture for each heritage group in one country, as
        {group suffix: (culture code, is_existing_culture)}."""
        result = {}
        excepted = {suffix: by_tag[tag] for suffix, by_tag in self.exceptions.items() if tag in by_tag}
        for suffix, culture in self.cultures.items():
            if suffix not in excepted and suffix not in excluded_groups[tag]:
                result[suffix] = (culture.code, False)
        for suffix, culture_code in excepted.items():
            if culture_code and suffix not in excluded_groups[tag]:
                result[suffix] = (culture_code, True)
        return result

    def fallback_assignment(self, excluded_groups):
        """The assignment for a country that joins the set during the game: every group any of
        the set's countries gets, with the culture most of them use for it."""
        counts = defaultdict(Counter)
        for tag in self.countries:
            for suffix, value in self.assignment(tag, excluded_groups).items():
                counts[suffix][value] += 1
        return {suffix: max(values, key=lambda value: (values[value], value)) for suffix, values in counts.items()}


def mix_names(heritage_names, source_names, rng, minimum=20):
    """Half of the national culture's names, and as many from the heritage group's pool, which
    tops the list up to at least `minimum` names when the national culture has few."""
    if not heritage_names or not source_names:
        return sorted(heritage_names or source_names)
    source_count = max(1, len(source_names) // 2)
    heritage_count = min(len(heritage_names), max(source_count, minimum - source_count))
    picked = rng.sample(sorted(heritage_names), heritage_count) + rng.sample(sorted(source_names), source_count)
    return sorted(set(picked))


class Nation:
    """Cultures that make up one national identity, whose countries all share a culture set:
    north_german and south_german are German, yankee and dixie American."""

    def __init__(self, name, cultures, major=False, name_key=None):
        self.name = name
        self.code = name_to_code(name)
        self.cultures = list(cultures)  # the first is the source culture of the nation's set
        self.major = major
        self.name_key = name_key  # the game's localization key for the name, to translate it

    def __repr__(self):
        return self.code

    def contains(self, culture_codes):
        return set(culture_codes) <= set(self.cultures)


def get_nations(hand_nations, formable_nations, localization, all_countries):
    """All nations, in the order to try them: the hand-written ones (which replace a formable
    nation of the same name), then the formable ones, largest and major formations first, so
    that a country lands in Germany rather than the Confederation of the Rhine."""
    # a hand-made nation's name is translated as the adjective of a country called that, or else
    # of a country whose cultures are exactly the nation's (Québécois: Quebec's)
    by_text, by_cultures = {}, {}
    for key, text in sorted(localization.items()):
        if key.endswith('_ADJ'):
            by_text.setdefault(text, key)
    for tag, country in sorted(all_countries.items()):
        by_cultures.setdefault(frozenset(country.cultures), f'{tag}_ADJ')
    nations = [Nation(name, codes, name_key=by_text.get(name) or by_cultures.get(frozenset(codes)))
               for name, codes in hand_nations.items()]
    hand_codes = {n.code for n in nations}
    formable_nations = [n for n in formable_nations if n.code not in hand_codes]
    return nations + sorted(formable_nations, key=lambda n: (-len(n.cultures), not n.major, n.code))


def get_culture_sets(countries, cultures, nations, formables, config, warn, hand_made=True):
    """Group countries into culture sets:
    1. a country in config.ADDITIONAL_ASSIGNMENTS goes where that says;
    2. a country whose primary cultures all belong to one nation joins the nation's set;
    3. a country with one primary culture joins that culture's set;
    4. a country with several joins the set of its first-listed culture, if that has one,
       unless it is a formable country or in config.OWN_SETS: those get a set of their own,
       named after them.
    Then config.SET_SOURCE_CULTURES bases sets on a culture of its choosing. With hand_made off,
    neither it nor ADDITIONAL_ASSIGNMENTS is used, to see what the rules alone do."""
    assignments = config.ADDITIONAL_ASSIGNMENTS if hand_made else {}
    source_cultures = config.SET_SOURCE_CULTURES if hand_made else {}
    assigned = {tag for tags in assignments.values() for tag in tags}
    sets = {}

    def join(code, name, source, tag, name_key):
        if code not in sets:
            sets[code] = CultureSet(name, code, source, name_key)
        sets[code].countries.append(tag)

    def nation_of(culture_codes):
        return next((nation for nation in nations if nation.contains(culture_codes)), None)

    several = []
    for country in countries:
        if country.code in assigned:
            continue
        nation = nation_of(country.cultures)
        if nation:
            join(nation.code, nation.name, cultures[nation.cultures[0]], country.code, nation.name_key)
        elif len(country.cultures) == 1:
            source = cultures[country.cultures[0]]
            join(source.code, source.name, source, country.code, source.code)
        else:
            several.append(country)
    for country in several:
        first = country.cultures[0]
        nation = nation_of([first])
        if country.code in formables or country.code in config.OWN_SETS:
            join(name_to_code(country.adj), country.adj, cultures[first], country.code, f'{country.code}_ADJ')
        elif nation:
            join(nation.code, nation.name, cultures[nation.cultures[0]], country.code, nation.name_key)
        elif first in sets:
            sets[first].countries.append(country.code)
        else:
            join(name_to_code(country.adj), country.adj, cultures[first], country.code, f'{country.code}_ADJ')

    country_codes = {country.code for country in countries}
    nations_by_code = {nation.code: nation for nation in nations}
    for code, tags in assignments.items():
        tags = [tag for tag in tags if tag in country_codes]
        if code not in sets and code in nations_by_code:
            nation = nations_by_code[code]
            sets[code] = CultureSet(nation.name, code, cultures[nation.cultures[0]], nation.name_key)
        if code not in sets:
            if code not in cultures:
                warn(f"assignment target {code} is neither a set nor a culture; skipped {tags}")
                continue
            sets[code] = CultureSet(cultures[code].name, code, cultures[code], code)
        sets[code].countries.extend(tags)

    for code, culture_code in source_cultures.items():
        if code in sets:
            sets[code].source_culture = cultures[culture_code]

    return [culture_set for culture_set in sets.values() if culture_set.countries]


def add_exceptions(culture_sets, exceptions, group_suffixes, warn):
    by_tag = {tag: culture_set for culture_set in culture_sets for tag in culture_set.countries}
    by_code = {culture_set.code: culture_set for culture_set in culture_sets}
    tag_specific = []
    set_wide = []
    for target, group, culture_code in exceptions:
        if group not in group_suffixes:
            raise ValueError(f"Unknown heritage group {group!r} in exception {target}")
        if isinstance(target, list):
            for tag in target:
                if tag in by_tag:
                    tag_specific.append((by_tag[tag], tag, group, culture_code))
                else:
                    warn(f"exception for {tag} ({group}) skipped: country is not in any set")
        elif target in by_code:
            culture_set = by_code[target]
            set_wide.extend((culture_set, tag, group, culture_code) for tag in culture_set.countries)
        else:
            warn(f"exception for set {target} ({group}) skipped: no such set")
    for culture_set, tag, group, culture_code in tag_specific:
        culture_set.exceptions.setdefault(group, {})[tag] = culture_code
    for culture_set, tag, group, culture_code in set_wide:
        culture_set.exceptions.setdefault(group, {}).setdefault(tag, culture_code)
