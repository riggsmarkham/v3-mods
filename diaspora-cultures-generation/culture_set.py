import random
from collections import Counter

from culture import Culture
from file_utils import name_to_code


class CultureSet:
    """A national identity (American, Japanese, ...) and the diaspora cultures that
    immigrants of each other heritage group assimilate into in its countries."""

    def __init__(self, name, code, source_culture):
        self.name = name
        self.code = code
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

    def typical_assignment(self, excluded_groups):
        """The assignment most of the set's countries share."""
        counts = Counter(tuple(sorted(self.assignment(tag, excluded_groups).items()))
                         for tag in self.countries)
        return dict(counts.most_common(1)[0][0]) if counts else {}


def mix_names(heritage_names, source_names, rng):
    """Half of the names come from the heritage group, half from the national culture."""
    if not heritage_names or not source_names:
        return sorted(heritage_names or source_names)
    count = max(1, min(len(heritage_names), len(source_names)) // 2)
    picked = rng.sample(sorted(heritage_names), count) + rng.sample(sorted(source_names), count)
    return sorted(set(picked))


def get_culture_sets(countries, cultures, config, warn):
    """Group countries into culture sets: single-culture countries by their culture,
    multi-culture countries by their adjective, plus the hand-made sets and assignments."""
    assigned = {tag for tags in config.ADDITIONAL_ASSIGNMENTS.values() for tag in tags}
    sets = {}
    for country in countries:
        if country.code in assigned:
            continue
        source = cultures[country.cultures[0]]
        if len(country.cultures) > 1:
            name, code = country.adj, name_to_code(country.adj)
        else:
            name, code = source.name, source.code
        if code not in sets:
            sets[code] = CultureSet(name, code, source)
        sets[code].countries.append(country.code)

    for name, culture_code in config.ADDITIONAL_CULTURE_SETS.items():
        culture_set = CultureSet(name, name_to_code(name), cultures[culture_code])
        if culture_set.code in sets:
            warn(f"additional set {name} replaces the automatic set {culture_set.code}")
            culture_set.countries = sets[culture_set.code].countries
        sets[culture_set.code] = culture_set

    country_codes = {country.code for country in countries}
    for code, tags in config.ADDITIONAL_ASSIGNMENTS.items():
        tags = [tag for tag in tags if tag in country_codes]
        if code not in sets:
            if code not in cultures:
                warn(f"assignment target {code} is neither a set nor a culture; skipped {tags}")
                continue
            sets[code] = CultureSet(cultures[code].name, code, cultures[code])
        sets[code].countries.extend(tags)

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
