from collections import Counter

import pdx_parser

GROUP_PREFIX = 'heritage_group_'


class HeritageGroup:
    """One vanilla heritage group (African, East Asian, ...). Each diaspora culture
    belongs to one of these, and every culture in the group shares its name pool."""

    def __init__(self, code, name, cultures, ethnicity=None):
        self.code = code                         # heritage_group_east_asian
        self.suffix = code[len(GROUP_PREFIX):]   # east_asian: used in culture codes and variables
        self.name = name                         # East Asian
        # The heritage trait of the group's diaspora cultures. Vanilla has one for Africans, used
        # by afro_american and the like; the generator defines the others.
        self.diaspora_heritage = f'heritage_{self.suffix}_diaspora'
        # Vanilla diaspora cultures don't add to the group's name pool: their names come from
        # their host's language (afro_american has English names).
        name_sources = [c for c in cultures if c.heritage != self.diaspora_heritage]
        self.names = {}
        for key in ('male_common_first_names', 'female_common_first_names', 'common_last_names'):
            pool = set()
            for culture in name_sources:
                pool.update(culture.names[key])
            self.names[key] = sorted(pool)
        if ethnicity:
            self.ethnicity = ethnicity
        else:
            counts = Counter()
            for culture in name_sources:
                for weight, ethnicity_key in culture.ethnicities:
                    counts[ethnicity_key] += float(weight)
            self.ethnicity = counts.most_common(1)[0][0]

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.code


def get_heritage_traits(discrimination_traits_dir):
    """Map every heritage trait to its heritage group."""
    traits = {}
    for path in sorted(discrimination_traits_dir.glob('*.txt')):
        for key, _, value in pdx_parser.parse_file(path).pairs():
            if isinstance(value, pdx_parser.Block) and value.get('type') == 'heritage':
                traits[key] = value.get('trait_group')
    return traits


def get_heritage_groups(cultures, localization, config):
    by_group = {}
    for culture in cultures.values():
        by_group.setdefault(culture.group, []).append(culture)
    groups = []
    for code in sorted(by_group):
        if not code or all(c.heritage in config.UNASSIMILATED_HERITAGES for c in by_group[code]):
            continue
        suffix = code[len(GROUP_PREFIX):]
        groups.append(HeritageGroup(
            code=code,
            name=localization.get(code, suffix.replace('_', ' ').title()),
            cultures=by_group[code],
            ethnicity=config.ETHNICITY_OVERRIDES.get(suffix),
        ))
    return groups
