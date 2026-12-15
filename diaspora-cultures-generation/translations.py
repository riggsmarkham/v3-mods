"""Names of the generated cultures and diaspora heritages in the game's other languages.

They're built from the game's own translations of heritage groups, cultures and country
adjectives, joined the way the game names its own mixed cultures in each language: Afro-American
is Afroamerikanisch in German, アフリカ系アメリカ in Japanese and 非裔美利坚 in Chinese, so
East Asian-American becomes Ostasiatisch-amerikanisch, 東アジア系アメリカ and 东亚裔美利坚.
Where the game has no translation of a word, the English one stands in.
"""

from collections import defaultdict
from pathlib import Path

from file_utils import load_localization

LANGUAGES = ['braz_por', 'french', 'german', 'japanese', 'korean', 'polish', 'russian',
             'simp_chinese', 'spanish', 'turkish']


def lower_first(text):
    return text[:1].lower() + text[1:]


def joined(group, connector, nation):
    """group + connector + nation, unless the group already ends with the connector (the game's
    Japanese Indigenous American group is 先住アメリカ系)."""
    return f"{group}{nation}" if group.endswith(connector) else f"{group}{connector}{nation}"


def spanish_feminine(adjective):
    """The feminine of a Spanish adjective, to agree with "cultura" as the game's culture names
    do (mexicana): the country adjectives are masculine (mexicano, alemán, japonés)."""
    words = adjective.split(' ')
    word = words[0]
    if word.endswith('o'):
        word = word[:-1] + 'a'
    elif word[-2:] in ('án', 'én', 'ín', 'ón', 'ún'):
        word = word[:-2] + 'aeiou'['áéíóú'.index(word[-2])] + 'na'
    elif word.endswith('és'):
        word = word[:-2] + 'esa'
    elif word.endswith('or'):
        word += 'a'
    return ' '.join([word] + words[1:])


def russian_plural_adjective(stem):
    """The game's Russian country adjectives are stems (Канадск), declined by its text system;
    culture names are plural (Восточные азиаты), so the plural ending goes on."""
    if stem[-1:] in 'кгхжшщч':
        return stem + 'ие'
    if stem[-1:].isalpha() and stem[-1:] not in 'аеёиоуыэюяйь':
        return stem + 'ые'
    return stem


def turkish_noun(group):
    """Afrikalı (African) -> Afrika (Africa), for "Afrika kökenli" (of African origin)."""
    for suffix in ('lı', 'li', 'lu', 'lü'):
        if group.endswith(suffix) and len(group) > len(suffix) + 2:
            return group[:-len(suffix)]
    return group


CULTURE_NAMES = {
    'braz_por': lambda group, nation: f"{nation} {group}",
    'french': lambda group, nation: f"{nation} {lower_first(group)}",
    'german': lambda group, nation: f"{group}-{lower_first(nation)}",
    'japanese': lambda group, nation: joined(group, '系', nation),
    'korean': lambda group, nation: joined(group, '계 ', nation),
    'polish': lambda group, nation: f"{nation} ({lower_first(group)})",
    'simp_chinese': lambda group, nation: joined(group, '裔', nation),
    'spanish': lambda group, nation: f"{nation} {group}",
    'turkish': lambda group, nation: f"{turkish_noun(group)} kökenli {nation}",
}

HERITAGE_NAMES = {
    'braz_por': lambda group: f"{group} Diáspora",
    'french': lambda group: f"{group} de diaspora",
    'german': lambda group: f"Diaspora-{lower_first(group)}",
    'japanese': lambda group: f"{group}・ディアスポラ",
    'korean': lambda group: f"{group} 이주민",
    'polish': lambda group: f"{group} diasporyczna",
    'russian': lambda group: f"{group} (диаспора)",
    'simp_chinese': lambda group: f"{group}裔",
    'spanish': lambda group: f"{group} de diáspora",
    'turkish': lambda group: f"{turkish_noun(group)} Diasporası",
}


class Translator:
    """Translates the generated names into one language."""

    def __init__(self, game_dir, language, english, all_countries):
        self.language = language
        self.english = english
        self.all_countries = all_countries
        self.localization = load_localization(
            Path(game_dir) / 'localization' / language,
            priority_files=(f'cultures_l_{language}.yml', f'countries_l_{language}.yml'))
        self.untranslated = set()

    def word(self, key, english_text):
        text = self.localization.get(key) if key else None
        if not text:
            self.untranslated.add(key or english_text)
            return english_text
        return text

    def group(self, group):
        return self.word(group.code, group.name)

    def heritage_name(self, group):
        return HERITAGE_NAMES[self.language](self.group(group))

    def culture_name(self, culture_set, group):
        group_name = self.group(group)
        key = culture_set.name_key
        if self.language == 'russian':
            adjective = self.adjective_key(culture_set)
            if adjective:
                return f"{russian_plural_adjective(self.word(adjective, culture_set.name))} {lower_first(group_name)}"
            return f"{group_name} ({lower_first(self.word(key, culture_set.name))})"
        nation = self.word(key, culture_set.name)
        if self.language == 'spanish' and key and key.endswith('_ADJ'):
            nation = spanish_feminine(nation)
        return CULTURE_NAMES[self.language](group_name, nation)

    def disambiguate(self, culture_names, set_of):
        """Two sets can share a translated name: Mali and the Mari people are both マリ in
        Japanese and 马里 in Chinese. Where they do, a set whose name isn't its source culture's
        gets that culture's name in brackets: 東アジア系マリ（バンバラ）."""
        by_name = defaultdict(list)
        for code, name in culture_names.items():
            by_name[name].append(code)
        for name, codes in by_name.items():
            if len(codes) < 2:
                continue
            for code in codes:
                culture_set = set_of[code]
                source = self.word(culture_set.source_culture.code, culture_set.source_culture.name)
                if source != self.word(culture_set.name_key, culture_set.name):
                    brackets = '（{}）' if self.language in ('japanese', 'simp_chinese') else ' ({})'
                    culture_names[code] = name + brackets.format(source)

    def adjective_key(self, culture_set):
        """A country adjective for the set: its own name's, or that of one of its countries whose
        English adjective is the set's name (MEX_ADJ for the Mexican culture's set)."""
        if culture_set.name_key and culture_set.name_key.endswith('_ADJ'):
            return culture_set.name_key
        for tag in sorted(culture_set.countries):
            if self.english.get(f'{tag}_ADJ') == culture_set.name:
                return f'{tag}_ADJ'
        return None
