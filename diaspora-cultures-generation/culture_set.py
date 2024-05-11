from copy import deepcopy
import random

import file_utils

class CultureSet:
    def __init__(self, name, code, source_culture):
        self.name = name
        self.code = code
        self.source_culture = source_culture
        self.countries = []
        self.exceptions = {}
        self.cultures = []

    def create_cultures(self, heritages):
        for heritage in filter(lambda x: x.code != self.source_culture.heritage, heritages):
            valid_countries = []
            if heritage.code in self.exceptions:
                for country_code in self.countries:
                    if country_code not in self.exceptions[heritage.code]:
                        valid_countries.append(country_code)
            else:
                valid_countries = self.countries
            if not valid_countries:
                continue
            new_culture = deepcopy(self.source_culture)
            new_culture.code = self.code + '_' + heritage.name_code
            new_culture.name = heritage.name + '-' + self.name
            random.seed(new_culture.code)
            new_culture.color = [round(random.random(), 2), round(random.random(), 2),  round(random.random(), 2)]

            new_culture.heritage = heritage.code
            if 'african_settler' in new_culture.other_traits:
                new_culture.other_traits.remove('african_settler')

            random.seed(new_culture.code)
            new_culture.male_common_first_names = mix_names(heritage.male_common_first_names, self.source_culture.male_common_first_names)
            random.seed(new_culture.code)
            new_culture.female_common_first_names = mix_names(heritage.female_common_first_names, self.source_culture.female_common_first_names)
            random.seed(new_culture.code)
            new_culture.common_last_names = mix_names(heritage.common_last_names, self.source_culture.common_last_names)
            new_culture.male_noble_first_names = []
            new_culture.female_noble_first_names = []
            new_culture.noble_last_names = []
            new_culture.male_regal_first_names = []
            new_culture.female_regal_first_names = []
            new_culture.regal_last_names = []

            new_culture.ethnicities = heritage.ethnicities
            new_culture.tags = valid_countries
            self.cultures.append(new_culture)

    def get_assignment_text(self, first_line):
        string_list = []
        permutation_dict = dict()
        if not self.exceptions or len(self.countries) == 1:
            permutation_dict[self.specific_assignment_string(self.countries[0])] = self.countries
        else:
            for country_code in self.countries:
                assignment_string = self.specific_assignment_string(country_code)
                if assignment_string not in permutation_dict:
                    permutation_dict[assignment_string] = []
                permutation_dict[assignment_string].append(country_code)
        for string, countries in permutation_dict.items():
            if first_line:
                string_list.append("\tif = { limit = {")
            else:
                string_list.append("\t} else_if = { limit = {")
            if len(countries) == 1:
                string_list.append(f" c:{countries[0]} ?= this }}\n")
            else:
                string_list.append("\n\t\t\tOR = {\n")
                for country_code in sorted(countries):
                    string_list.append(f"\t\t\t\tc:{country_code} ?= this\n")
                string_list.append("\t\t\t}\n\t\t}\n")
            string_list.append(string)
        return ''.join(string_list)

    def specific_assignment_string(self, country_code):
        string_list = []
        exceptions = dict()
        for heritage, exception_dict in self.exceptions.items():
            if country_code in exception_dict:
                exceptions[heritage] = exception_dict[country_code]
        for culture in sorted(self.cultures, key=lambda x: x.code):
            if culture.heritage not in exceptions:
                string_list.append(f"\t\tset_variable = {{ name = {culture.heritage[:-9]}_diaspora_culture value = cu:{culture.code} }}\n")
        for heritage, culture_code in exceptions.items():
            if culture_code:
                string_list.append(f"\t\tset_variable = {{ name = {heritage[:-9]}_diaspora_culture value = cu:{culture_code} }}\n")
                string_list.append(f"\t\tset_variable = {heritage[:-9]}_diaspora_spawned\n")
        return ''.join(string_list)

def mix_names(list_1, list_2):
    count = min(len(list_1) // 2, len(list_2) // 2)
    return sorted(sorted(list_1, key=lambda x: random.random())[:count] + sorted(list_2, key=lambda x: random.random())[:count])

def get_culture_sets(countries, cultures, additional, assignments):
    culture_dict = {x.code : x for x in cultures}
    assignment_list = [country for tag_list in assignments.values() for country in tag_list]
    code_dict = {}
    for country in countries:
        if country.code not in assignment_list:
            name, code, source_culture = "", "", None
            if len(country.cultures) > 1:
                name = country.adj
                code = country.code.lower() # change code to just come from the adjective
                source_culture = culture_dict[country.cultures[0]]
            else:
                source_culture = culture_dict[country.cultures[0]]
                name = source_culture.name
                code = source_culture.code
            if code not in code_dict:
                new_set = CultureSet(name, code, source_culture)
                new_set.countries.append(country.code)
                code_dict[code] = new_set
            else:
                code_dict[code].countries.append(country.code)
    for name, culture_code in additional.items():
        new_set = CultureSet(name, name_to_code(name), culture_dict[culture_code])
        code_dict[new_set.code] = new_set
    for code, tags in assignments.items():
        code_dict[code].countries.extend(tags)
    return list(code_dict.values())

def name_to_code(name):
    return file_utils.convert_to_ascii(name.lower()).replace(' ', '_').replace('-', '_')

def add_exceptions(culture_sets, exceptions):
    country_dict = {country: culture_set for culture_set in culture_sets for country in culture_set.countries}
    code_dict = {culture_set.code: culture_set for culture_set in culture_sets}
    for exception in exceptions:
        if isinstance(exception[0], list):
            for country_code in exception[0]:
                culture_set = country_dict[country_code]
                if exception[1] not in culture_set.exceptions:
                    culture_set.exceptions[exception[1]] = dict()
                culture_set.exceptions[exception[1]][country_code] = exception[2]
        else:
            culture_set = code_dict[exception[0]]
            if exception[1] not in culture_set.exceptions:
                culture_set.exceptions[exception[1]] = dict()
            for country_code in culture_set.countries:
                if country_code not in culture_set.exceptions[exception[1]]:
                    culture_set.exceptions[exception[1]][country_code] = exception[2]
