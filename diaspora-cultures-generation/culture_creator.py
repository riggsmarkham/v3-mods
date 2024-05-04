from copy import deepcopy
import random
import re

def files_to_elements(filelist):
    elements = []
    for filename in filelist:
        with open(filename, 'r') as file:
            elements.extend(string_to_elements(file.read()))
    return elements

def string_to_elements(input):
    elements = []
    opening = [i.start() for i in re.finditer(r'\w+\s*=[^}{]*{', input)]
    closing = [i.start() for i in re.finditer('}', input)]
    oi = 0
    ci = 0
    while (oi < len(opening) and ci < len(closing)):
        start_index = opening[oi]
        end_index = -1
        balance = 1
        oi += 1
        while end_index == -1:
            if oi < len(opening) and opening[oi] < closing[ci]:
                balance += 1
                oi += 1
            else:
                balance -= 1
                if balance == 0:
                    end_index = closing[ci]
                ci += 1
        elements.append(input[start_index:end_index+1])
    return elements

class Culture:
    def __init__(self, input):
        self.code = re.search(r'(\w+)\s*=\s*{.*', input, re.DOTALL).group(1)
        self.name = ''
        self.color = []
        self.religion = re.search(r'.*religion\s*=\s*(\w+).*', input, re.DOTALL).group(1)
        self.obsessions = check_for_list(input, 'obsessions')
        traits = re.search(r'.*traits\s*=\s*{([^}]*)}.*', input, re.DOTALL).group(1).strip().split()
        self.heritage = traits[[idx for idx, s in enumerate(traits) if s.endswith('heritage')][0]]
        self.other_traits = list(filter(lambda x: not x.endswith('heritage'), traits))

        self.male_common_first_names = re.search(r'.*male_common_first_names\s*=\s*{([^}]*)}.*', input, re.DOTALL).group(1).strip().split()
        self.female_common_first_names = re.search(r'.*female_common_first_names\s*=\s*{([^}]*)}.*', input, re.DOTALL).group(1).strip().split()
        self.common_last_names = re.search(r'.*common_last_names\s*=\s*{([^}]*)}.*', input, re.DOTALL).group(1).strip().split()
        self.male_noble_first_names = check_for_list(input, 'male_noble_first_names')
        self.female_noble_first_names = check_for_list(input, 'female_noble_first_names')
        self.noble_last_names = check_for_list(input, 'noble_last_names')
        self.male_regal_first_names = check_for_list(input, 'male_regal_first_names')
        self.female_regal_first_names = check_for_list(input, 'female_regal_first_names')
        self.regal_last_names = check_for_list(input, 'regal_last_names')

        self.ethnicities = [x.strip() for x in re.search(r'.*ethnicities\s*=\s*{([^}]*)}.*', input, re.DOTALL).group(1).strip().splitlines()]
        self.graphics = re.search(r'.*graphics\s*=\s*(\w+).*', input, re.DOTALL).group(1)

        self.tags = []

    def __str__(self) -> str:
        if self.name:
            return str(self.name)
        else:
            return self.code
    
    def file_format(self, only_ascii) -> str:
        lines = []
        first_line = f"{self.code} = {{"
        if self.name or self.tags:
            first_line += ' #'
        if self.name:
            first_line += ' ' + (self.name if not only_ascii else convert_to_ascii(self.name))
        if self.tags:
            first_line += ' (' + ' '.join(self.tags) + ')'
        lines.append(first_line)
        if self.color:
            lines.append(f"\tcolor = hsv {{ {self.color[0]} {self.color[1]} {self.color[2]} }}")
        lines.append(f"\treligion = {self.religion}")
        lines.append(f"\ttraits = {{ {self.heritage} {' '.join(self.other_traits)} }}")
        if self.obsessions:
            lines.append("\tobsessions = {")
            lines.extend([f"\t\t{obsession}" for obsession in self.obsessions])
            lines.append("\t}")
        lines.append("\tmale_common_first_names = {")
        lines.extend(name_lines(self.male_common_first_names))
        lines.append("\t}")
        lines.append("\tfemale_common_first_names = {")
        lines.extend(name_lines(self.female_common_first_names))
        lines.append("\t}")
        lines.append("\tcommon_last_names = {")
        lines.extend(name_lines(self.common_last_names))
        lines.append("\t}")
        if self.male_noble_first_names:
            lines.append("\tmale_noble_first_names = {")
            lines.extend(name_lines(self.male_noble_first_names))
            lines.append("\t}")
        if self.female_noble_first_names:
            lines.append("\tfemale_noble_first_names = {")
            lines.extend(name_lines(self.female_noble_first_names))
            lines.append("\t}")
        if self.noble_last_names:
            lines.append("\tnoble_last_names = {")
            lines.extend(name_lines(self.noble_last_names))
            lines.append("\t}")
        if self.male_regal_first_names:
            lines.append("\tmale_regal_first_names = {")
            lines.extend(name_lines(self.male_regal_first_names))
            lines.append("\t}")
        if self.female_regal_first_names:
            lines.append("\tfemale_regal_first_names = {")
            lines.extend(name_lines(self.female_regal_first_names))
            lines.append("\t}")
        if self.regal_last_names:
            lines.append("\tregal_last_names = {")
            lines.extend(name_lines(self.regal_last_names))
            lines.append("\t}")
        lines.append("\tethnicities = {")
        lines.extend([f"\t\t{ethnicity}" for ethnicity in self.ethnicities])
        lines.append("\t}")
        lines.append(f"\tgraphics = {self.graphics}")
        lines.append("}\n\n")
        return '\n'.join(lines)

def check_for_list(input, key):
    pattern = '.*' + key + '\s*=\s*{([^}]*)}.*'
    match = re.search(pattern, input, re.DOTALL)
    if match != None:
        return match.group(1).strip().split()
    else:
        return []
    
def name_lines(name_list):
    grouped_names = {}
    for name in name_list:
        first_letter = name[0]
        if first_letter not in grouped_names:
            grouped_names[first_letter] = []
        grouped_names[first_letter].append(name)
    return sorted(["\t\t" + ' '.join(x) for x in grouped_names.values()])

def convert_to_ascii(name):
    ascii_equivalents = {
        "ñ": "n",
        "é": "e",
        "á": "a",
        "ç": "c",
        "ā": "a"
        # Add more mappings as needed
    }
    ascii_string = name
    for utf8_char, ascii_char in ascii_equivalents.items():
        ascii_string = ascii_string.replace(utf8_char, ascii_char)
    return ascii_string
    
def files_to_culture_dict(filelist):
    elements = files_to_elements(filelist)
    culture_dict = dict()
    for element in elements:
        culture = Culture(element)
        culture_dict[culture.code] = culture
    return culture_dict

def files_to_culture_list(filelist):
    elements = files_to_elements(filelist)
    culture_list = []
    for i in range(len(elements)):
        culture_list.append(Culture(elements[i]))
        if i % 100 == 0:
            print(i)
    return culture_list

culture_dict = files_to_culture_dict(["diaspora-cultures-generation/00_cultures.txt",
                                      "diaspora-cultures-generation/00_additional_cultures.txt"])
print("Cultures: ", len(culture_dict))

def files_to_culture_name_dict(filelist):
    culture_name_dict = {}
    pattern = r'([\w-]+):.*?"(.+?)"'
    for filename in filelist:
        with open(filename, 'r', encoding="utf-8") as file:
            data = file.read()
            matches = re.finditer(pattern, data)
            for match in matches:
                culture_name_dict[match.group(1)] = match.group(2)
    return culture_name_dict

culture_name_dict = files_to_culture_name_dict(["diaspora-cultures-generation/cultures_l_english.yml"])
print("Culture Names: " + str(len(culture_name_dict)))
# for k, v in culture_name_dict.items():
#     print(k + ": " + v)

def files_to_country_adj_dict(filelist):
    country_adj_dict = {}
    pattern = r'([\w-]+)_[Aa][Dd][Jj]:.*?"(.+?)"'
    for filename in filelist:
        with open(filename, 'r', encoding="utf-8") as file:
            data = file.read()
            matches = re.finditer(pattern, data)
            for match in matches:
                country_adj_dict[match.group(1)] = match.group(2)
    return country_adj_dict

country_adj_dict = files_to_country_adj_dict(["diaspora-cultures-generation/countries_l_english.yml",
                                              "diaspora-cultures-generation/content_1_l_english.yml",
                                              "diaspora-cultures-generation/content_3_l_english.yml",
                                              "diaspora-cultures-generation/content_103_l_english.yml"])
print("Country Adjectives: " + str(len(country_adj_dict)))
# for k, v in country_adj_dict.items():
#     print(k + ": " + v)

def extract_country_info(filelist):
    country_info = {}
    pattern = r'(\w{3})\s*=\s*{.*?tier\s*=\s*(\w+).*?cultures\s*=\s*{([^}]*)}[^}]*}'
    for filename in filelist:
        with open(filename, 'r') as file:
            data = file.read()
            matches = re.finditer(pattern, data, re.DOTALL)
            
            for match in matches:
                country_code = match.group(1)
                tier = match.group(2)
                cultures = match.group(3).strip().split()
                
                country_info[country_code] = {
                    'tier': tier,
                    'cultures': cultures
                }

    return country_info

tier_dict = {
    'hegemony': '1',
    'empire': '2',
    'kingdom': '3',
    'grand_principality': '4',
    'principality': '5',
    'city_state': '6'
}

country_files = ["diaspora-cultures-generation/00_countries.txt",
                 "diaspora-cultures-generation/01_africa.txt",
                 "diaspora-cultures-generation/01_pacific_and_australasia.txt"]

country_info = extract_country_info(country_files)

print("Countries: ",len(country_info))


# multicultural_countries = dict((k, v) for k, v in country_info.items() if len(v['cultures']) > 1)

# print("Multicultural Countries: ",len(multicultural_countries))

# for k, v in multicultural_countries.items():
#     print(k + ": " + str(v['cultures']))

# weird_multicultural_countries = dict((k, v) for k, v in multicultural_countries.items() if v['cultures'] == sorted(v['cultures']) and len(v['cultures']) > 1)

# print("Weird Multicultural Countries: ",len(weird_multicultural_countries))

# for k, v in weird_multicultural_countries.items():
#     print(k + ": " + str(v['cultures']))

# truly_multicultural_countries = {}
# for country_code, info in multicultural_countries.items():
#     total = len(info['cultures'])
#     trait_dict = dict()
#     for culture in info['cultures']:
#         religion = culture_dict[culture].religion
#         if religion not in trait_dict:
#             trait_dict[religion] = 0
#         trait_dict[religion] += 1
#         heritage = culture_dict[culture].heritage
#         if heritage not in trait_dict:
#             trait_dict[heritage] = 0
#         trait_dict[heritage] += 0
#         for trait in culture_dict[culture].other_traits:
#             if trait not in trait_dict:
#                 trait_dict[trait] = 0
#             trait_dict[trait] += 1
#     differing_traits = {}
#     for k, v in trait_dict.items():
#         if v != total:
#             differing_traits[k] = round(v / total, 2)
#     if len(differing_traits) != 0:
#         truly_multicultural_countries[country_code] = {
#             'traits': differing_traits
#         }

# print("Truly Multicultural Countries: ",len(truly_multicultural_countries))

# for key in truly_multicultural_countries:
#     print(key + ": " + str(truly_multicultural_countries[key]['traits']))

# for key in truly_multicultural_countries:
#     if key in weird_multicultural_countries:
#         print(key + ": " + str(weird_multicultural_countries[key]['cultures']) + " - " + str(truly_multicultural_countries[key]['traits']))

# boring_countries = {}
# for code in list(filter(lambda x: x not in multicultural_countries, country_info)):
#     boring_countries[code] = country_info[code]

# print("Boring Countries: ", len(boring_countries))

class Heritage:
    def __init__(self, code, name, cultures, ethnicity):
        self.code = code;
        self.name = name
        self.name_code = name.lower().replace(' ', '_')
        male_first_set = set()
        female_first_set = set()
        last_set = set()
        for key, culture in cultures.items():
            if (culture.heritage == self.code):
                male_first_set.update(culture.male_common_first_names)
                female_first_set.update(culture.female_common_first_names)
                last_set.update(culture.common_last_names)
        self.male_common_first_names = sorted(list(male_first_set))
        self.female_common_first_names = sorted(list(female_first_set))
        self.common_last_names = sorted(list(last_set))
        self.ethnicities = ["1 = " + ethnicity]

    def __str__(self) -> str:
        return self.name
    
def mix_names(list_1, list_2):
    count = min(len(list_1) // 2, len(list_2) // 2)
    return sorted(sorted(list_1, key=lambda x: random.random())[:count] + sorted(list_2, key=lambda x: random.random())[:count])

heritage_list = [
    Heritage('indigenous_american_heritage','Indigenous American',culture_dict, 'native_american'),
    Heritage('southeast_asian_heritage','Southeast Asian',culture_dict, 'south_east_asian'),
    Heritage('indigenous_oceanic_heritage','Indigenous Oceanic',culture_dict, 'polynesian'),
    Heritage('european_heritage','European',culture_dict, 'caucasian'),
    Heritage('south_asian_heritage','South Asian',culture_dict, 'indian'),
    Heritage('east_asian_heritage','East Asian',culture_dict, 'asian'),
    Heritage('african_heritage','African',culture_dict, 'african'),
    Heritage('north_asian_heritage','North Asian',culture_dict, 'circumpolar'),
    Heritage('middle_eastern_heritage','Middle Eastern',culture_dict, 'arab'),
    Heritage('central_asian_heritage','Central Asian',culture_dict, 'central_asian')
]

# ethnicity_set = set()
# graphics_set = set()
# big_set = set()
# for key, culture in culture_dict.items():
#     ethnicity_set.update(culture.ethnicities)
#     graphics_set.add(culture.graphics)
#     big_set.add(culture.heritage + " " + culture.graphics + " " + str(culture.ethnicities))
# print(ethnicity_set)
# print(graphics_set)
# print(big_set)

special_dict = {
    'BHT': 'marathi',
    'IDN': 'javan',
    'CHI': 'han'
}

def create_diaspora_cultures(countries, cultures, heritages) -> list:
    new_cultures = []
    new_culture_dict = {}
    for code, country in countries.items():
        first_culture = cultures[country['cultures'][0]]
        if code in special_dict:
            first_culture = cultures[special_dict[code]]
        key = code.lower() if len(country['cultures']) > 1 else first_culture.code
        name_suffix = country_adj_dict[code] if len(country['cultures']) > 1 else culture_name_dict[key]
        if key not in new_culture_dict:
            new_culture_list = []
            for heritage in filter(lambda x: x.code != first_culture.heritage, heritages):
                new_culture = deepcopy(first_culture)
                new_culture.code = key + '_' + heritage.name_code
                random.seed(new_culture.code)
                new_culture.name = heritage.name + '-' + name_suffix
                new_culture.color = [round(random.random(), 2), round(random.random(), 2),  round(random.random(), 2)]

                new_culture.heritage = heritage.code
                if 'african_settler' in new_culture.other_traits:
                    new_culture.other_traits.remove('african_settler')
                # new_culture.other_traits.insert(0, heritage.name_code + '_diaspora_culture_group')

                new_culture.male_common_first_names = mix_names(heritage.male_common_first_names, first_culture.male_common_first_names)
                new_culture.female_common_first_names = mix_names(heritage.female_common_first_names, first_culture.female_common_first_names)
                new_culture.common_last_names = mix_names(heritage.common_last_names, first_culture.common_last_names)
                new_culture.male_noble_first_names = []
                new_culture.female_noble_first_names = []
                new_culture.noble_last_names = []
                new_culture.male_regal_first_names = []
                new_culture.female_regal_first_names = []
                new_culture.regal_last_names = []

                new_culture.ethnicities = heritage.ethnicities
                new_culture.tags.append(code)
                new_culture_list.append(new_culture)
            new_culture_dict[key] = new_culture_list
            new_cultures.extend(new_culture_list)
        else:
            for new_culture in new_culture_dict[key]:
                new_culture.tags.append(code)
    return new_cultures

def write_cultures_to_files(cultures, culture_filename, culture_name_filename):
    with open(culture_filename, 'w', encoding='utf-8-sig') as culture_file, \
        open(culture_name_filename, 'w', encoding='utf-8-sig') as culture_name_file:
        # open(culture_group_filename, 'w', encoding='utf-8-sig') as culture_group_file:
        culture_name_file.write("l_english:\n")
        # for heritage in heritages:
        #     if heritage.name_code != "african":
        #         culture_group_file.write(f'{heritage.name_code}_diaspora_culture_group = {{}}\n')
        #         culture_name_file.write(f' {heritage.name_code}_diaspora_culture_group: "{heritage.name} Diaspora"\n')
        for culture in cultures:
            culture_file.write(culture.file_format(True))
            culture_name_file.write(f' {culture.code}: "{culture.name}"\n')

culture_filename = "diaspora-cultures/common/cultures/diaspora_cultures.txt"
culture_name_filename = "diaspora-cultures/localization/english/diaspora_cultures_l_english.yml"
culture_group_filename = "diaspora-cultures/common/discrimination_traits/diaspora_culture_groups.txt"
new_cultures = create_diaspora_cultures(country_info, culture_dict, heritage_list)
write_cultures_to_files(new_cultures, culture_filename, culture_name_filename)

# culture_list = files_to_culture_list(["diaspora-cultures/common/cultures/diaspora_cultures.txt"])
# print(len(culture_list))
# unique_dict = dict()
# for culture in culture_list:
#     trait_string = culture.religion + ' ' + " ".join(sorted(culture.other_traits))
#     if trait_string in unique_dict:
#         unique_dict[trait_string].add(culture.code[:3])
#     else:
#         unique_dict[trait_string] = {culture.code[:3]}

# unique_dict = dict()
# for key in filter(lambda x: len(country_info[x]['cultures']) == 1, country_info):
#     cultures = country_info[key]['cultures']
#     tier = country_info[key]['tier']
#     for i in range(len(cultures)):
#         culture = cultures[i]
#         text = ('P' if (i == 0) else 'S') + tier_dict[tier] + '-' + key
#         if culture in unique_dict:
#             unique_dict[culture].append(text)
#         else:
#             unique_dict[culture] = [text]

# unique_dict = dict()
# for culture_name in culture_dict:
#     culture = culture_dict[culture_name]
#     trait_string = culture.heritage + ' ' + culture.religion + ' ' + " ".join(sorted(culture.other_traits))
#     if trait_string in unique_dict:
#         unique_dict[trait_string].add(culture.code)
#     else:
#         unique_dict[trait_string] = {culture.code}

# print_list = sorted([key + " -> " + str(sorted(unique_dict[key])) for key in unique_dict if len(unique_dict[key]) > 0])
# for s in print_list:
#     print(s)

# for key in filter(lambda x: len(country_info[x]['cultures']) > 1, country_info):
#     print(key + " -> " + str(country_info[key]['cultures']))

# def write_assignment_effect(cultures, filename):
#     pattern = '^(\w+)_(?:indigenous_american|southeast_asian|indigenous_oceanic|european|south_asian|east_asian|african|north_asian|middle_eastern|central_asian)'
#     code_country_dict = {}
#     code_culture_dict = {}
#     for culture in cultures:
#         code = re.search(pattern, culture.code).group(1)
#         if code not in code_country_dict:
#             code_country_dict[code] = culture.tags
#             code_culture_dict[code] = []
#         code_culture_dict[code].append(culture.code)
#     with open(filename, 'w', encoding='utf-8-sig') as file:
#         first_line = True
#         file.write("set_diaspora_cultures = {\n")
#         for code, tags in code_country_dict.items():
#             if first_line:
#                 file.write("\tif = { limit = {")
#                 first_line = False
#             else:
#                 file.write("\t} else_if = { limit = {")
#             if len(tags) == 1:
#                 file.write(f" c:{tags[0].upper()} ?= this }}\n")
#             else:
#                 file.write("\n\t\t\tOR = {\n")
#                 for tag in tags:
#                     file.write(f"\t\t\t\tc:{tag.upper()} ?= this\n")
#                 file.write("\t\t\t}\n\t\t}\n")
#             for culture in code_culture_dict[code]:
#                 file.write(f"\t\tset_variable = {{ name = {culture[len(code) + 1:]}_diaspora_culture value = cu:{culture} }}\n")
#         file.write("\t}\n}\n")

# write_assignment_effect(new_cultures, "diaspora-cultures/common/scripted_effects/diaspora_assignment_effect.txt")