from copy import deepcopy

import pdx_parser
from file_utils import to_ascii

COMMON_NAME_KEYS = [
    'male_common_first_names',
    'female_common_first_names',
    'common_last_names',
]
EXTRA_NAME_KEYS = [
    'female_common_last_names',
    'male_noble_first_names',
    'female_noble_first_names',
    'noble_last_names',
    'female_noble_last_names',
    'male_regal_first_names',
    'female_regal_first_names',
    'regal_last_names',
    'female_regal_last_names',
]


class Culture:
    def __init__(self, code):
        self.code = code
        self.name = ''
        self.color = None          # (kind, [components]) e.g. ('hsv', ['0.1', '0.2', '0.3'])
        self.religion = ''
        self.heritage = ''
        self.group = ''            # heritage group, e.g. heritage_group_african
        self.language = ''
        self.traditions = []
        self.obsessions = []
        self.taboos = []
        self.name_format = None
        self.names = {key: [] for key in COMMON_NAME_KEYS + EXTRA_NAME_KEYS}
        self.ethnicities = []      # [(weight, ethnicity)]
        self.graphics = ''
        self.tags = []             # countries using this culture (for generated cultures)

    @classmethod
    def from_block(cls, code, block):
        culture = cls(code)
        color = block.get('color')
        if isinstance(color, pdx_parser.TypedBlock):
            culture.color = (color.kind, color.block.values())
        elif isinstance(color, pdx_parser.Block):
            culture.color = ('rgb', color.values())
        culture.religion = block.get('religion', '')
        culture.heritage = block.get('heritage', '')
        culture.language = block.get('language', '')
        culture.traditions = block.get_list('traditions')
        culture.obsessions = block.get_list('obsessions')
        culture.taboos = block.get_list('taboos')
        culture.name_format = block.get('name_format')
        for key in culture.names:
            culture.names[key] = block.get_list(key)
        ethnicities = block.get('ethnicities')
        if isinstance(ethnicities, pdx_parser.Block):
            culture.ethnicities = [(k, v) for k, _, v in ethnicities.pairs()]
        culture.graphics = block.get('graphics', '')
        return culture

    def copy(self):
        return deepcopy(self)

    def __str__(self):
        return self.name or self.code

    def __repr__(self):
        return self.code

    def file_format(self):
        header = f"{self.code} = {{"
        comment = []
        if self.name:
            comment.append(to_ascii(self.name))
        if self.tags:
            comment.append('(' + ' '.join(sorted(self.tags)) + ')')
        if comment:
            header += ' # ' + ' '.join(comment)
        lines = [header]
        if self.color:
            kind, components = self.color
            lines.append(f"\tcolor = {kind}{{ {' '.join(components)} }}")
        lines.append(f"\treligion = {self.religion}")
        lines.append(f"\theritage = {self.heritage}")
        lines.append(f"\tlanguage = {self.language}")
        lines.append(f"\ttraditions = {{ {' '.join(self.traditions)} }}".replace('{  }', '{ }'))
        if self.obsessions:
            lines.append(f"\tobsessions = {{ {' '.join(self.obsessions)} }}")
        if self.taboos:
            lines.append(f"\ttaboos = {{ {' '.join(self.taboos)} }}")
        if self.name_format:
            lines.append(f"\tname_format = {self.name_format}")
        for key in COMMON_NAME_KEYS + EXTRA_NAME_KEYS:
            if self.names[key] or key in COMMON_NAME_KEYS:
                lines.append(f"\t{key} = {{")
                lines.extend(name_lines(self.names[key]))
                lines.append("\t}")
        lines.append("\tethnicities = {")
        lines.extend(f"\t\t{weight} = {ethnicity}" for weight, ethnicity in self.ethnicities)
        lines.append("\t}")
        lines.append(f"\tgraphics = {self.graphics}")
        lines.append("}\n\n")
        return '\n'.join(lines)


def name_lines(name_list):
    """Group names onto one line per starting letter, like the vanilla files."""
    grouped = {}
    for name in name_list:
        grouped.setdefault(name[0].upper(), []).append(name)
    return [f"\t\t{' '.join(grouped[letter])}" for letter in sorted(grouped)]


def get_cultures(cultures_dir, localization, heritage_groups):
    """Parse every vanilla culture, attaching its English name and heritage group."""
    cultures = {}
    for path in sorted(cultures_dir.glob('*.txt')):
        block = pdx_parser.parse_file(path)
        for code, _, value in block.pairs():
            if isinstance(value, pdx_parser.Block):
                culture = Culture.from_block(code, value)
                culture.name = localization.get(code, '')
                culture.group = heritage_groups.get(culture.heritage, '')
                cultures[code] = culture
    return cultures
