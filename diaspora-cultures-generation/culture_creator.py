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

        self.male_common_first_names = check_for_list(input, 'male_common_first_names')
        self.female_common_first_names = check_for_list(input, 'female_common_first_names')
        self.common_last_names = check_for_list(input, 'common_last_names')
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
    pattern = '.*\s' + key + '\s*=\s*{([^}]*)}.*'
    match = re.search(pattern, input, re.DOTALL)
    if match != None:
        text = match.group(1).strip()
        if '#' in text:
            return remove_commented_lines(text).split()
        else:
            return text.split()
    else:
        return []
    
def remove_commented_lines(input):
    lines = input.splitlines()
    for i, line in enumerate(lines):
        if '#' in line:
            hash_index = line.index('#')
            lines[i] = line[:hash_index]
    return '\n'.join(lines)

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
                                              "diaspora-cultures-generation/content_4_l_english.yml",
                                              "diaspora-cultures-generation/content_103_l_english.yml"])
print("Country Adjectives: " + str(len(country_adj_dict)))

class Country:
    def __init__(self, input):
        self.code = re.search(r'(\w{3})\s*=\s*{.*', input, re.DOTALL).group(1)
        self.adj = ''
        self.color = []
        self.country_type = re.search(r'.*country_type\s*=\s*(\w+)', input, re.DOTALL).group(1)
        self.tier = re.search(r'.*tier\s*=\s*(\w+)', input, re.DOTALL).group(1)
        self.cultures = re.search(r'.*cultures\s*=\s*{([^}]*)}', input, re.DOTALL).group(1).strip().split()
        capital_match = re.search(r'.*\scapital\s*=\s*(\w+)', input, re.DOTALL)
        self.capital = capital_match.group(1) if capital_match != None else ""
        named_match = re.search(r'.*is_named_from_capital\s*=\s*(\w+)', input, re.DOTALL)
        self.is_named_from_capital = named_match != None and named_match.group(1) == "yes"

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

country_list = [Country(text) for text in files_to_elements(country_files)]
# for el in country_list:
#     print(el.__dict__)

# for capital, codes in capital_dict.items():
#     # print(capital + " " + str(codes))

print("Countries: ",len(country_info))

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

class UnitedCultures:
    def __init__(self, name, original_culture, tags):
        self.name = name
        self.original_culture = original_culture
        self.tags = tags

special_culture_list = [
    UnitedCultures("Indian", "marathi", ['BHT', 'HND']),
    UnitedCultures("Indonesian", "javan", ['IDN']),
    UnitedCultures("Chinese", "han",
                   ['CHI', 'HNA', 'AHU', 'ZHI', 'SHN', 'GUI', 'GNG', 'SIH', 'SHA', 'XIB', 'TPG', 'LAN',
                    'FRS', 'YUE']), # All han_chinese cultures
    UnitedCultures("Scandinavian", "swedish",
                   ['SCA', 'SWE', 'SCN', 'NOR', 'JAN', 'DEN', 'GRN', 'ICL']),
    UnitedCultures("Italian", "north_italian",
                   ['ITA', 'LOM', 'LUC', 'MOD', 'PAP', 'PAR', 'SAR', 'TRE', 'TUS', 'VEN', 'RSM', 'SIC']),
    UnitedCultures("British", "british",
                   ['GBR', 'ENG', 'COL', 'BIC', 'CNW', 'SCO', 'ULS', 'SAF']),
    UnitedCultures("German", "north_german",
                   ['GER', 'PRU', 'WES', 'POM', 'ANH', 'BRA', 'BRE', 'DZG', 'FRM', 'HAM', 'HAN', 'HES',
                    'HOL', 'LUB', 'MEC', 'NAS', 'OLD', 'SAX', 'NGF', 'COB', 'MEI', 'WEI', 'SCW', 'HEK',
                    'LIP', 'SCM', 'MST', 'WLD', 'RHE', 'AUS', 'BAD', 'BAV', 'WUR', 'SGF', 'HOH', 'SCH',
                    'HRE', 'RHN']), # Maybe remove HRE
    UnitedCultures("American", "yankee",
                   ['USA', 'CSA', 'FSA', 'CAL', 'DES', 'TEX', 'NEN', 'ORG', 'UOM', 'NCR', 'SCR', 'CLI',
                    'GRG', 'FLR']),
    UnitedCultures("Canadian", "anglo_canadian",
                   ['CAN', 'NEW', 'HBC', 'ONT', 'NBS', 'NVS']),
    UnitedCultures("Québécois", "franco_canadian", ['QUE']),
    UnitedCultures("Brazilian", "brazilian",
                   ['BRZ', 'MNG', 'PRA', 'BHI', 'EQT', 'PAU', 'PNI', 'CTR']),
    UnitedCultures("Ethiopian", "amhara",
                   ['ETH', 'SHW', 'TGR', 'GJM', 'BGM', 'WLO', 'BRN', 'WLG']),
    UnitedCultures("Maghrebi", "maghrebi",
                   ['ALD', 'CON', 'MAS', 'MOR', 'MGB', 'TRI', 'TUN', 'TRZ', 'OUA']), # SAH, TUG, AIT are only berber
    UnitedCultures("Arab", "bedouin",
                   ['ARA', 'EOT', 'EGY', 'IRQ', 'SYR', 'LEB', 'PAL', 'ABU', 'HDJ', 'NEJ', 'OMA', 'JAB',
                    'BHN', 'MAH', 'KAT', 'LAH', 'YEM', 'ZAI']),
    UnitedCultures("Caribeño", "caribeno", ['DOM']),
    UnitedCultures("West Indian", "afro_caribbean",
                   ['WIN', 'JAM', 'BAH']),
    UnitedCultures("Sierra Leonean", "afro_caribbean", ['SIL']),
    UnitedCultures("Liberian", "afro_american", ['LIB']),
    UnitedCultures("Haitian", "afro_antillean", ['HAI']),
    UnitedCultures("Romanian", "romanian", ['TRS']),
    UnitedCultures("Russian", "russian", ["DON"]),
    UnitedCultures("Czech", "czech", ["CZH"]),
    UnitedCultures("Dutch", "dutch", ["UNL"]),
    UnitedCultures("Polish", "polish", ["PLC"]),
    UnitedCultures("Ukrainian", "ukrainian", ["GAL"]),
    UnitedCultures("Siberian", "siberian",
                   ['SIB', 'FER', 'TNS', 'YAK']),
    UnitedCultures("Thai", "thai", ['CMI']),
    UnitedCultures("Japanese", "japanese", ['EZO']),
    UnitedCultures("Platinean", "platinean", ['PRG']),
    UnitedCultures("Ainu", "ainu", ['SKH']),
    UnitedCultures("Bornean", "bornean", ['KLT']),
    UnitedCultures("Somali", "somali", ['HAR']),
    UnitedCultures("Bakongo", "bakongo", ['YKA']),
    UnitedCultures("Mande", "mande", ['BRG']),
    UnitedCultures("Nilotic", "nilotic", ['TRK']),
    UnitedCultures("Turtle Islander", "iroquoian", ['TIS']),
    UnitedCultures("American Indian", "cherokee", ['SEQ']),
    UnitedCultures("Sidama", "sidama", ['KFA', 'SDM']),
    UnitedCultures("Fulbe", "fulbe", ['BND', 'FTR']),
    UnitedCultures("Mongo", "mongo", ['BOB', 'BNG']),
    UnitedCultures("Fur", "fur", ['DFR', 'DAK']),
    UnitedCultures("Khoisan", "khoisan", ['WBL']),
    UnitedCultures("Equatorial Bantu", "equatorial_bantu", ['DFT']),
    UnitedCultures("Luo", "luo", ['ACH']),
    UnitedCultures("Baganda", "baganda", ['BNY', 'ANK']),
    UnitedCultures("Lacustrine Bantu", "lacustrine_bantu", ['KRG']),
    UnitedCultures("Lunda", "lunda",
                   ['KSN', 'CHK', 'LND'])
]

def special_cultures_to_dict(special_culture_list):
    special_culture_dict = dict()
    for united_culture in special_culture_list:
        for tag in united_culture.tags:
            special_culture_dict[tag] = united_culture
    return special_culture_dict

special_culture_dict = special_cultures_to_dict(special_culture_list)

# country_files = ["diaspora-cultures-generation/african_strategic_regions.txt",
#                  "diaspora-cultures-generation/east_asia_strategic_regions.txt",
#                  "diaspora-cultures-generation/europe_strategic_regions.txt",
#                  "diaspora-cultures-generation/north_america_strategic_regions.txt",
#                  "diaspora-cultures-generation/south_america_strategic_regions.txt",
#                  "diaspora-cultures-generation/west_south_asia_strategic_regions.txt"]

# region_dict = {}
# for text in files_to_elements(country_files):
#     region_dict[re.search(r'(\w+)\s*=\s*{.*', text, re.DOTALL).group(1)] = text

# def get_strategic_region(state):
#     for region, text in region_dict.items():
#         if state in text:
#             return region
#     return None


# for country in country_list:
#     region = get_strategic_region(country.capital)
#     if region != None:
#         if region not in capital_dict:
#             capital_dict[region] = set()
#         if country.code in special_culture_dict:
#             capital_dict[region].add(culture_dict[special_culture_dict[country.code].original_culture].heritage)
#         else:
#             capital_dict[region].add(culture_dict[country.cultures[0]].heritage)
# for el in capital_dict:
#     print(el + " " + str(capital_dict[el]))
# for country in country_list:
#     region = get_strategic_region(country.capital)
#     if region != None:
#         if region not in capital_dict:
#             capital_dict[region] = set()
#         capital_dict[region].add(country.code)
# for el in capital_dict:
#     print(el + " " + str(capital_dict[el]))
# for region in region_dict:
#     capital_dict = {}
#     for country in country_list:
#         if get_strategic_region(country.capital) == region:
#             heritage = culture_dict[special_culture_dict[country.code].original_culture].heritage if country.code in special_culture_dict else culture_dict[country.cultures[0]].heritage
#             if heritage not in capital_dict:
#                 capital_dict[heritage] = set()
#             capital_dict[heritage].add(country.code)
#     print(region)
#     for el in capital_dict:
#         print(el + " " + str(capital_dict[el]))
#     print()

existing_culture_dict = {
    "american_african": "afro_american",
    "maghrebi_african": "haratin",
    "brazilian_african": "afro_brazilian",
    "caribeno_african": "afro_caribeno",
    "mkt_african": "afro_caribbean",
    "lou_african": "afro_antillean",
    "haratin_middle_eastern": "bidan",
    "afro_american_european": "dixie",
    "afro_american_indigenous_american": "american_indigenous_american",
    "afro_american_southeast_asian": "american_southeast_asian",
    "afro_american_indigenous_oceanic": "american_indigenous_oceanic",
    "afro_american_south_asian": "american_south_asian",
    "afro_american_east_asian": "american_east_asian",
    "afro_american_north_asian": "american_north_asian",
    "afro_american_middle_eastern": "american_middle_eastern",
    "afro_american_central_asian": "american_central_asian",
    "afro_brazilian_european": "brazilian",
    "afro_brazilian_indigenous_american": "brazilian_indigenous_american",
    "afro_brazilian_southeast_asian": "brazilian_southeast_asian",
    "afro_brazilian_indigenous_oceanic": "brazilian_indigenous_oceanic",
    "afro_brazilian_south_asian": "brazilian_south_asian",
    "afro_brazilian_east_asian": "brazilian_east_asian",
    "afro_brazilian_north_asian": "brazilian_north_asian",
    "afro_brazilian_middle_eastern": "brazilian_middle_eastern",
    "afro_brazilian_central_asian": "brazilian_central_asian"
}

additional_tag_assignments = {
    "american_indigenous_american": ["ASA"],
    "american_southeast_asian": ["ASA"],
    "american_indigenous_oceanic": ["ASA"],
    "american_south_asian": ["ASA"],
    "american_east_asian": ["ASA"],
    "american_north_asian": ["ASA"],
    "american_middle_eastern": ["ASA"],
    "american_central_asian": ["ASA"],
    "brazilian_indigenous_american": ["AGJ"],
    "brazilian_southeast_asian": ["AGJ"],
    "brazilian_indigenous_oceanic": ["AGJ"],
    "brazilian_south_asian": ["AGJ"],
    "brazilian_east_asian": ["AGJ"],
    "brazilian_north_asian": ["AGJ"],
    "brazilian_middle_eastern": ["AGJ"],
    "brazilian_central_asian": ["AGJ"]
}

fully_defined_tags = {
    "ASA": "afro_american",
    "AGJ": "afro_brazilian"
}

# for region in region_dict:
#     capital_dict = {}
#     for country in country_list:
#         if get_strategic_region(country.capital) == region:
#             heritage = culture_dict[special_culture_dict[country.code].original_culture].heritage if country.code in special_culture_dict else culture_dict[country.cultures[0]].heritage
#             if heritage not in capital_dict:
#                 capital_dict[heritage] = set()
#             capital_dict[heritage].add(country.code)
#     print(region)
#     for el in capital_dict:
#         print(el + " " + str(capital_dict[el]))
#     print()


# for key in country_info:
#     print(key + ": " + country_adj_dict[key] + " " + country_info[key]['cultures'][0])


blocked_heritages = {
    "african_heritage": ['NAL', 'ORA', 'SAF', 'TRN'],
    "southeast_asian_heritage": ['LAN', 'PPU', 'DEI'],
    "east_asian_heritage": ['YUZ', 'MGL', 'SKH', 'AIN'],
    "indigenous_oceania_heritage": ['NSW', 'NZL', 'TAS', 'WAS', 'SAS', 'AST'],
    "indigenous_american_heritage":
        ['ONT', 'CAN', 'NEW', 'QUE', 'HBC', 'NBS', 'NVS', 'FSA', 'NEN', 'COL', 'ORG', 'CAL',
         'DES', 'UOM', 'TEX', 'LOU', 'GRG', 'CSA', 'SCR', 'USA', 'FLR', 'NCR', 'CLI', 'ASA',
         'RIO', 'MEX', 'HON', 'YUC', 'UCA', 'COS', 'ALT', 'ELS', 'GUA', 'PNM', 'NIC', 'FND',
         'PCO', 'DOM', 'CUB', 'BAH', 'WIN', 'HAI', 'JAM', 'AGJ', 'MNG', 'PAU', 'URU', 'BHI',
         'EQT', 'BRZ', 'PRA', 'PNI', 'CTR', 'NPU', 'PBC', 'ECU', 'BOL', 'SPU', 'PEU', 'ARG',
         'CHL', 'PLT', 'PRG', 'GCO', 'VNZ', 'CLM'],
    "middle_eastern_heritage": ['CYP', 'BYZ', 'ISR', 'GEO', 'CIR', 'DON', 'ARM', 'KLM'],
    "south_asian_heritage": ['BIC', 'LAD', 'SIK', 'TIB', 'BHU'],
    "north_asian_heritage": ['KOR', 'PRM'],
    "european_heritage": ['IUS', 'NCA', 'CRI'],
    "central_asian_heritage": ['PER']
}

def create_diaspora_cultures(countries, cultures, heritages, special_cultures, existing_culture_dict) -> list:
    new_cultures = []
    new_culture_dict = {}
    for code, country in countries.items():
        source_culture, key, name_suffix = None, "", ""
        if code in special_cultures:
            source_culture = cultures[special_cultures[code].original_culture]
            key = convert_to_ascii(special_cultures[code].name.lower()).replace(' ', '_')
            name_suffix = special_cultures[code].name
        elif len(country['cultures']) > 1:
            source_culture = cultures[country['cultures'][0]]
            key = code.lower()
            name_suffix = country_adj_dict[code]
        else:
            source_culture = cultures[country['cultures'][0]]
            key = source_culture.code
            name_suffix = culture_name_dict[key]

        if key not in new_culture_dict:
            new_culture_list = []
            for heritage in filter(lambda x: x.code != source_culture.heritage, heritages):
                new_culture = deepcopy(source_culture)
                new_culture.code = key + '_' + heritage.name_code
                if new_culture.code in existing_culture_dict:
                    continue
                new_culture.name = heritage.name + '-' + name_suffix
                random.seed(new_culture.code)
                new_culture.color = [round(random.random(), 2), round(random.random(), 2),  round(random.random(), 2)]

                new_culture.heritage = heritage.code
                if 'african_settler' in new_culture.other_traits:
                    new_culture.other_traits.remove('african_settler')

                random.seed(new_culture.code)
                new_culture.male_common_first_names = mix_names(heritage.male_common_first_names, source_culture.male_common_first_names)
                random.seed(new_culture.code)
                new_culture.female_common_first_names = mix_names(heritage.female_common_first_names, source_culture.female_common_first_names)
                random.seed(new_culture.code)
                new_culture.common_last_names = mix_names(heritage.common_last_names, source_culture.common_last_names)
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

def update_tags(cultures, additional_tag_assignments):
    for culture in cultures:
        if culture.code in additional_tag_assignments:
            culture.tags.extend(additional_tag_assignments[culture.code])

def write_cultures_to_files(cultures, culture_filename, culture_name_filename):
    with open(culture_filename, 'w', encoding='utf-8-sig') as culture_file, \
        open(culture_name_filename, 'w', encoding='utf-8-sig') as culture_name_file:
        culture_name_file.write("l_english:\n")
        for culture in cultures:
            culture_file.write(culture.file_format(True))
            culture_name_file.write(f' {culture.code}: "{culture.name}"\n')

culture_filename = "diaspora-cultures/common/cultures/diaspora_cultures.txt"
culture_name_filename = "diaspora-cultures/localization/english/diaspora_cultures_l_english.yml"
new_cultures = create_diaspora_cultures(country_info, culture_dict, heritage_list, special_culture_dict, existing_culture_dict)
update_tags(new_cultures, additional_tag_assignments)
write_cultures_to_files(new_cultures, culture_filename, culture_name_filename)

def write_assignment_effect(cultures, existing_culture_dict, fully_defined_tags, filename):
    pattern = '^(\w+)_(indigenous_american|southeast_asian|indigenous_oceanic|european|south_asian|east_asian|african|north_asian|middle_eastern|central_asian)'
    code_country_dict = {}
    code_culture_dict = {}
    culture_heritage_dict = {}
    for culture in cultures:
        code = re.search(pattern, culture.code).group(1)
        heritage = re.search(pattern, culture.code).group(2)
        if code not in code_country_dict:
            code_country_dict[code] = list(filter(lambda x: x not in fully_defined_tags, culture.tags))
            code_culture_dict[code] = []
        code_culture_dict[code].append(culture.code)
        culture_heritage_dict[culture.code] = heritage
    all_new_cultures = [culture.code for culture in cultures]
    for existing_code, replacement_code in existing_culture_dict.items():
        code = re.search(pattern, existing_code).group(1)
        heritage = re.search(pattern, existing_code).group(2)
        if code not in code_culture_dict:
            code_culture_dict[code] = []
        code_culture_dict[code].append(replacement_code)
        culture_heritage_dict[replacement_code] = heritage
    for tag, code in fully_defined_tags.items():
        code_country_dict[code] = [tag]
    with open(filename, 'w', encoding='utf-8-sig') as file:
        first_line = True
        file.write("set_diaspora_cultures = {\n")
        for code, tags in code_country_dict.items():
            # print(code)
            if first_line:
                file.write("\tif = { limit = {")
                first_line = False
            else:
                file.write("\t} else_if = { limit = {")
            if len(tags) == 1:
                file.write(f" c:{tags[0].upper()} ?= this }}\n")
            else:
                file.write("\n\t\t\tOR = {\n")
                for tag in tags:
                    file.write(f"\t\t\t\tc:{tag.upper()} ?= this\n")
                file.write("\t\t\t}\n\t\t}\n")
            for culture in code_culture_dict[code]:
                file.write(f"\t\tset_variable = {{ name = {culture_heritage_dict[culture]}_diaspora_culture value = cu:{culture} }}\n")
                if culture not in all_new_cultures:
                    file.write(f"\t\tset_variable = {culture_heritage_dict[culture]}_diaspora_spawned\n")
        file.write("\t}\n}\n")

write_assignment_effect(new_cultures, existing_culture_dict, fully_defined_tags,
                        "diaspora-cultures/common/scripted_effects/diaspora_assignment_effect.txt")