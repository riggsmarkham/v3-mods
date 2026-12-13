import config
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

# create culture sets
culture_sets = get_culture_sets(countries, cultures, config.ADDITIONAL_CULTURE_SETS, config.ADDITIONAL_ASSIGNMENTS)

# add exceptions to culture sets
add_exceptions(culture_sets, config.EXCEPTIONS)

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
