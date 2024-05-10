import re
import file_utils 

country_files = ["diaspora-cultures-generation/african_strategic_regions.txt",
                 "diaspora-cultures-generation/east_asia_strategic_regions.txt",
                 "diaspora-cultures-generation/europe_strategic_regions.txt",
                 "diaspora-cultures-generation/north_america_strategic_regions.txt",
                 "diaspora-cultures-generation/south_america_strategic_regions.txt",
                 "diaspora-cultures-generation/west_south_asia_strategic_regions.txt"]

region_dict = {}
for text in file_utils.files_to_elements(country_files):
    region_dict[re.search(r'(\w+)\s*=\s*{.*', text, re.DOTALL).group(1)] = text

def get_strategic_region(state):
    for region, text in region_dict.items():
        if state in text:
            return region
    return None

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

def print_regions(country_list, culture_dict, special_culture_dict):
    for region in region_dict:
        capital_dict = {}
        for country in country_list:
            if get_strategic_region(country.capital) == region:
                heritage = culture_dict[special_culture_dict[country.code].original_culture].heritage if country.code in special_culture_dict else culture_dict[country.cultures[0]].heritage
                if heritage not in capital_dict:
                    capital_dict[heritage] = set()
                capital_dict[heritage].add(country.code)
        print(region)
        for el in capital_dict:
            print(el + " " + str(capital_dict[el]))
        print()
