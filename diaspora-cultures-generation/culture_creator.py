from culture import get_cultures
from country import get_countries
from heritage import get_heritages
from culture_set import get_culture_sets, add_exceptions

# read existing cultures (including their names)
culture_files = [
    "diaspora-cultures-generation/cultures/00_cultures.txt",
    "diaspora-cultures-generation/cultures/00_additional_cultures.txt",
]
culture_name_files = [
    "diaspora-cultures-generation/localization/cultures_l_english.yml",
    "diaspora-cultures-generation/localization/content_3_l_english.yml",
    "diaspora-cultures-generation/localization/content_103_l_english.yml",
]
cultures = get_cultures(culture_files, culture_name_files)

# read existing countries (including their adjectives)
country_files = [
    "diaspora-cultures-generation/countries/00_countries.txt",
    "diaspora-cultures-generation/countries/01_africa.txt",
    "diaspora-cultures-generation/countries/01_pacific_and_australasia.txt",
]
country_name_files = [
    "diaspora-cultures-generation/localization/countries_l_english.yml",
    "diaspora-cultures-generation/localization/content_1_l_english.yml",
    "diaspora-cultures-generation/localization/content_3_l_english.yml",
    "diaspora-cultures-generation/localization/content_4_l_english.yml",
    "diaspora-cultures-generation/localization/content_103_l_english.yml",
]
countries = get_countries(country_files, country_name_files)

# get all possible heritages from the cultures
heritages = get_heritages(cultures)

# define additional culture sets
additional_culture_sets = {
    "Indian": "marathi",
    "Indonesian": "javan",
    "Chinese": "han",
    "Québécois": "franco_canadian",
    "Arab": "bedouin",
    "West Indian": "afro_caribbean",
    "Sierra Leonean": "afro_caribbean",
    "Liberian": "afro_american",
    "Haitian": "afro_antillean",
    "Turtle Islander": "iroquoian",
    "Mongo": "mongo"
}

additional_assignments = {
    "indian": ['BHT', 'HND'],
    "indonesian": ['IDN'],
    "chinese": ['CHI', 'HNA', 'AHU', 'ZHI', 'SHN', 'GUI', 'GNG', 'SIH',
                'SHA', 'XIB', 'TPG', 'LAN', 'FRS', 'YUE'], # All han_chinese cultures
    "quebecois": ['QUE'],
    "arab": ['ARA', 'EOT', 'EGY', 'IRQ', 'SYR', 'LEB', 'PAL', 'ABU',
             'HDJ', 'NEJ', 'OMA', 'JAB', 'BHN', 'MAH', 'KAT', 'LAH',
             'YEM', 'ZAI', 'ARB'],
    "west_indian": ['WIN', 'JAM', 'BAH'],
    "sierra_leonean": ['SIL'],
    "liberian": ['LIB'],
    "haitian": ['HAI'],
    "turtle_islander": ['TIS'],
    "mongo": ['BOB', 'BNG'],
    "german": ['PRU', 'WES', 'POM', 'ANH', 'BRA', 'BRE', 'DZG', 'FRM',
               'HAM', 'HAN', 'HES', 'HOL', 'LUB', 'MEC', 'NAS', 'OLD',
               'SAX', 'NGF', 'COB', 'MEI', 'WEI', 'SCW', 'HEK', 'LIP',
               'SCM', 'MST', 'WLD', 'RHE', 'AUS', 'BAD', 'BAV', 'WUR',
               'SGF', 'HOH', 'SCH', 'HRE', 'RHN'], # Maybe remove HRE
    "british": ['ENG', 'COL', 'BIC', 'CNW', 'SCO', 'ULS', 'SAF'],
    "scandinavian": ['SWE', 'SCN', 'NOR', 'JAN', 'DEN', 'GRN', 'ICL'],
    "italian": ['LOM', 'LUC', 'MOD', 'PAP', 'PAR', 'SAR', 'TRE', 'TUS',
                'VEN', 'RSM', 'SIC'],
    "american": ['CSA', 'FSA', 'CAL', 'DES', 'TEX', 'NEN', 'ORG', 'UOM',
                 'NCR', 'SCR', 'CLI', 'GRG', 'FLR', 'ASA', 'SEQ'],
    "canadian": ['NEW', 'HBC', 'ONT', 'NBS', 'NVS'],
    "ethiopian": ['SHW', 'TGR', 'GJM', 'BGM', 'WLO', 'BRN', 'WLG'],
    "sidama": ['KFA'],
    "brazilian": ['MNG', 'PRA', 'BHI', 'EQT', 'PAU', 'PNI', 'CTR', 'AGJ'],
    "maghrebi": ['MGB', 'ALD', 'CON', 'MAS', 'MOR', 'TRZ', 'OUA'], # SAH, TUG, AIT are only berber
    "caribeno": ['DOM'],
    "romanian": ['TRS'],
    "russian": ["DON"],
    "czech": ["CZH"],
    "dutch": ["UNL"],
    "polish": ["PLC"],
    "ukrainian": ["GAL"],
    "siberian": ['SIB', 'FER'],
    "thai": ['CMI'],
    "japanese": ['EZO'],
    "platinean": ['PRG'],
    "ainu": ['SKH'],
    "bornean": ['KLT'],
    "somali": ['HAR'],
    "bakongo": ['YKA'],
    "mande": ['BRG'],
    "nilotic": ['TRK'],
    "fulbe": ['BND', 'FTR'],
    "fur": ['DFR', 'DAK'],
    "khoisan": ['WBL'],
    "equatorial_bantu": ['DFT'],
    "luo": ['ACH'],
    "baganda": ['BNY', 'ANK'],
    "lacustrine_bantu": ['KRG'],
    "lunda": ['KSN', 'CHK', 'LND'],
    "polynesian": ['PNS'],
    "tatar": ['IUS'],
    "panjabi": ['BHW'],
    "afghan": ['KAB', 'KAN', 'HER'],
    "uzbek": ['KUN', 'MAI']
}

# create culture sets
culture_sets = get_culture_sets(countries, cultures, additional_culture_sets, additional_assignments)

# define and add exceptions to culture sets
exceptions = [
    [['NAL', 'ORA', 'SAF', 'TRN'], "african_heritage", ""],
    ["russian", "central_asian_heritage", ""],
    ["north_caucasian", "central_asian_heritage", ""],
    [['PER', 'CHC', 'CHT', 'BKR', 'CHV', 'MRI', 'MAZ', 'MRD', 'UDM'], "central_asian_heritage", ""],
    [['YUZ'], "east_asian_heritage", ""],
    ["tatar", "european_heritage", ""],
    ["north_caucasian", "european_heritage", ""],
    [['KLM'], "european_heritage", ""],
    ["australian", "indigenous_oceanic_heritage", ""],
    ["afghan", "middle_eastern_heritage", ""],
    [['ISR', 'ARM', 'CHC'], "middle_eastern_heritage", ""],
    ["russian", "north_asian_heritage", ""],
    [['CHI'], "north_asian_heritage", ""],
    ["afghan", "south_asian_heritage", ""],
    [['BIC'], "south_asian_heritage", ""],
    [['LAN', 'DEI'], "southeast_asian_heritage", ""],
    ["american", "indigenous_american_heritage", ""],
    ["brazilian", "indigenous_american_heritage", ""],
    ["canadian", "indigenous_american_heritage", ""],
    ["caribeno", "indigenous_american_heritage", ""],
    ["central_american", "indigenous_american_heritage", ""],
    ["mexican", "indigenous_american_heritage", ""],
    ["north_andean", "indigenous_american_heritage", ""],
    ["platinean", "indigenous_american_heritage", ""],
    ["south_andean", "indigenous_american_heritage", ""],
    ["west_indian", "indigenous_american_heritage", ""],
    [['QUE', 'COL', 'LOU', 'FND', 'HAI'], "indigenous_american_heritage", ""],
    [['ASA'], "european_heritage", "dixie"],
    [['ASA'], "african_heritage", ""],
    [['SEQ'], "european_heritage", "dixie"],
    [['AGJ'], "european_heritage", "brazilian"],
    [['AGJ'], "african_heritage", ""],
    [['MKT'], "african_heritage", "afro_caribbean"],
    [['LOU'], "african_heritage", "afro_antillean"],
    ["american", "african_heritage", "afro_american"],
    ["maghrebi", "african_heritage", "haratin"],
    ["brazilian", "african_heritage", "afro_brazilian"],
    ["caribeno", "african_heritage", "afro_caribeno"],
    ["haratin", "middle_eastern_heritage", "bidan"]
]

add_exceptions(culture_sets, exceptions)

# create cultures for each culture set
for culture_set in culture_sets: culture_set.create_cultures(heritages)

# write to culture, assignment, and localization files using culture sets
def write_cultures_to_files(culture_sets, culture_filename, culture_name_filename):
    with open(culture_filename, 'w', encoding='utf-8-sig') as culture_file, \
        open(culture_name_filename, 'w', encoding='utf-8-sig') as culture_name_file:
        culture_name_file.write("l_english:\n")
        for culture_set in sorted(culture_sets, key=lambda x: x.code):
            for culture in sorted(culture_set.cultures, key=lambda x: x.code):
                culture_file.write(culture.file_format(True))
                culture_name_file.write(f' {culture.code}: "{culture.name}"\n')

def write_assignment_effect(culture_sets, filename):
    with open(filename, 'w', encoding='utf-8-sig') as file:
        first_line = True
        file.write("set_diaspora_cultures = {\n")
        for culture_set in sorted(culture_sets, key=lambda x: x.code):
            file.write(culture_set.get_assignment_text(first_line))
            if first_line:
                first_line = False
        file.write("\t}\n}\n")

culture_filename = "diaspora-cultures/common/cultures/diaspora_cultures.txt"
culture_name_filename = "diaspora-cultures/localization/english/diaspora_cultures_l_english.yml"
assignment_effect_filename = "diaspora-cultures/common/scripted_effects/diaspora_assignment_effect.txt"
write_cultures_to_files(culture_sets, culture_filename, culture_name_filename)
write_assignment_effect(culture_sets, assignment_effect_filename)
