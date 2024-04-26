from copy import deepcopy
from random import random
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
        self.name = re.search(r'(\w+)\s*=\s*{.*', input, re.DOTALL).group(1)
        # self.color = ''
        self.religion = re.search(r'.*religion\s*=\s*(\w+).*', input, re.DOTALL).group(1)
        self.obsessions = check_for_list(input, 'obsessions')
        self.traits = re.search(r'.*traits\s*=\s*{([^}]*)}.*', input, re.DOTALL).group(1).strip().split()
        self.heritage = self.traits[[idx for idx, s in enumerate(self.traits) if s.endswith('heritage')][0]]
        self.other_traits = list(filter(lambda x: not x.endswith('heritage'), self.traits))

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

    def __str__(self) -> str:
        return str(self.__dict__)
    
    def file_format(self) -> str:
        lines = []
        lines.append(f"{self.name} = {{")
        lines.append(f"\treligion = {self.religion}")
        lines.append(f"\ttraits = {{ {self.heritage} {' '.join(self.other_traits)} }}")
        if self.obsessions:
            lines.append("\tobsessions = {")
            lines.extend([f"\t\t{obsession}" for obsession in self.obsessions])
            lines.append("\t}")
        lines.append("\tmale_common_first_names = {")
        lines.extend([f"\t\t{name}" for name in self.male_common_first_names])
        lines.append("\t}")
        lines.append("\tfemale_common_first_names = {")
        lines.extend([f"\t\t{name}" for name in self.female_common_first_names])
        lines.append("\t}")
        lines.append("\tcommon_last_names = {")
        lines.extend([f"\t\t{name}" for name in self.common_last_names])
        lines.append("\t}")
        if self.male_noble_first_names:
            lines.append("\tmale_noble_first_names = {")
            lines.extend([f"\t\t{name}" for name in self.male_noble_first_names])
            lines.append("\t}")
        if self.female_noble_first_names:
            lines.append("\tfemale_noble_first_names = {")
            lines.extend([f"\t\t{name}" for name in self.female_noble_first_names])
            lines.append("\t}")
        if self.noble_last_names:
            lines.append("\tnoble_last_names = {")
            lines.extend([f"\t\t{name}" for name in self.noble_last_names])
            lines.append("\t}")
        if self.male_regal_first_names:
            lines.append("\tmale_regal_first_names = {")
            lines.extend([f"\t\t{name}" for name in self.male_regal_first_names])
            lines.append("\t}")
        if self.female_regal_first_names:
            lines.append("\tfemale_regal_first_names = {")
            lines.extend([f"\t\t{name}" for name in self.female_regal_first_names])
            lines.append("\t}")
        if self.regal_last_names:
            lines.append("\tregal_last_names = {")
            lines.extend([f"\t\t{name}" for name in self.regal_last_names])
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
    
def files_to_culture_dict(filelist):
    elements = files_to_elements(filelist)
    culture_dict = dict()
    for element in elements:
        culture = Culture(element)
        culture_dict[culture.name] = culture
    return culture_dict

culture_dict = files_to_culture_dict(["00_cultures.txt", "00_additional_cultures.txt"])
print("Cultures: ", len(culture_dict))
# print(culture_dict['misri'])

def extract_country_info(filelist):
    country_info = {}
    pattern = r'(\w{3})\s*=\s*{.*?cultures\s*=\s*{([^}]*)}[^}]*}'
    for filename in filelist:
        with open(filename, 'r') as file:
            data = file.read()
            matches = re.finditer(pattern, data, re.DOTALL)
            
            for match in matches:
                country_code = match.group(1)
                cultures = match.group(2).strip().split()
                
                country_info[country_code] = {
                    'cultures': cultures
                }

    return country_info

country_files = ["00_countries.txt",
         "01_africa.txt",
         "01_pacific_and_australasia.txt"]

country_info = extract_country_info(country_files)

print("Countries: ",len(country_info))


multicultural_countries = dict((k, v) for k, v in country_info.items() if len(v['cultures']) > 1)

print("Multicultural Countries: ",len(multicultural_countries))

# for k, v in multicultural_countries.items():
#     print(k + ": " + str(v['cultures']))

weird_multicultural_countries = dict((k, v) for k, v in multicultural_countries.items() if v['cultures'] == sorted(v['cultures']) and len(v['cultures']) > 1)

print("Weird Multicultural Countries: ",len(weird_multicultural_countries))

# for k, v in weird_multicultural_countries.items():
#     print(k + ": " + str(v['cultures']))

truly_multicultural_countries = {}
for country_code, info in multicultural_countries.items():
    total = len(info['cultures'])
    trait_dict = dict()
    for culture in info['cultures']:
        religion = culture_dict[culture].religion
        if religion not in trait_dict:
            trait_dict[religion] = 0
        trait_dict[religion] += 1
        for trait in culture_dict[culture].traits:
            if trait not in trait_dict:
                trait_dict[trait] = 0
            trait_dict[trait] += 1
    differing_traits = {}
    for k, v in trait_dict.items():
        if v != total:
            differing_traits[k] = round(v / total, 2)
    if len(differing_traits) != 0:
        truly_multicultural_countries[country_code] = {
            'traits': differing_traits
        }

print("Truly Multicultural Countries: ",len(truly_multicultural_countries))

# for key in truly_multicultural_countries:
#     print(key + ": " + str(truly_multicultural_countries[key]['traits']))

# for key in truly_multicultural_countries:
#     if key in weird_multicultural_countries:
#         print(key + ": " + str(weird_multicultural_countries[key]['cultures']) + " - " + str(truly_multicultural_countries[key]['traits']))

boring_countries = {}
for code in list(filter(lambda x: x not in multicultural_countries, country_info)):
    boring_countries[code] = country_info[code]

print("Boring Countries: ", len(boring_countries))

class Heritage:
    def __init__(self, code, name, cultures, ethnicity):
        self.code = code;
        self.name = name
        self.name_code = '_' + name.lower().replace(' ', '_')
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
        self.ethnicities = ["1 - " + ethnicity]

    def __str__(self) -> str:
        return self.name
    
    def mix_male_first_names(self, other_list) -> list:
        count = min(len(other_list) // 2, len(self.male_common_first_names))
        selected_list = sorted(self.male_common_first_names, key=lambda x: random())[:count]
        selected_other_list = sorted(other_list, key=lambda x: random())[:count]
        return sorted(selected_list + selected_other_list)

    def mix_female_first_names(self, other_list) -> list:
        count = min(len(other_list) // 2, len(self.female_common_first_names))
        selected_list = sorted(self.female_common_first_names, key=lambda x: random())[:count]
        selected_other_list = sorted(other_list, key=lambda x: random())[:count]
        return sorted(selected_list + selected_other_list)
        
    def mix_last_names(self, other_list) -> list:
        count = min(len(other_list) // 2, len(self.common_last_names))
        selected_list = sorted(self.common_last_names, key=lambda x: random())[:count]
        selected_other_list = sorted(other_list, key=lambda x: random())[:count]
        return sorted(selected_list + selected_other_list)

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

def create_assimilationist_cultures(countries, cultures, heritages) -> list:
    new_cultures = []
    for code, country in countries.items():
        first_culture = cultures[country['cultures'][0]]
        for heritage in filter(lambda x: x.code != first_culture.heritage, heritages):
            new_culture = deepcopy(first_culture)
            new_culture.name = code.lower() + heritage.name_code
            new_culture.heritage = heritage.code
            new_culture.male_common_first_names = heritage.mix_male_first_names(first_culture.male_common_first_names)
            new_culture.female_common_first_names = heritage.mix_female_first_names(first_culture.female_common_first_names)
            new_culture.common_last_names = heritage.mix_last_names(first_culture.common_last_names)
            new_culture.male_noble_first_names = []
            new_culture.female_noble_first_names = []
            new_culture.noble_last_names = []
            new_culture.male_regal_first_names = []
            new_culture.female_regal_first_names = []
            new_culture.regal_last_names = []
            new_culture.ethnicities = heritage.ethnicities
            new_cultures.append(new_culture)
    return new_cultures

def write_to_file(cultures, filename):
    with open(filename, 'w') as file:
        for culture in cultures:
            file.write(culture.file_format())

# filename = "assimilationist-cultures\\common\\cultures\\assimilationist_cultures.txt"
# new_cultures = create_assimilationist_cultures(country_info, culture_dict, heritage_list)
# write_to_file(new_cultures, filename)