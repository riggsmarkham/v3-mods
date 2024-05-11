from collections import Counter

class Heritage:
    # def __init__(self, code, name, cultures, ethnicity):
    #     self.code = code;
    #     self.name = name
    #     self.name_code = name.lower().replace(' ', '_')
    #     male_first_set = set()
    #     female_first_set = set()
    #     last_set = set()
    #     for key, culture in cultures.items():
    #         if (culture.heritage == self.code):
    #             male_first_set.update(culture.male_common_first_names)
    #             female_first_set.update(culture.female_common_first_names)
    #             last_set.update(culture.common_last_names)
    #     self.male_common_first_names = sorted(list(male_first_set))
    #     self.female_common_first_names = sorted(list(female_first_set))
    #     self.common_last_names = sorted(list(last_set))
    #     self.ethnicities = ["1 = " + ethnicity]

    def __init__(self, code, cultures):
        self.code = code
        self.name_code = code[:-9]
        self.name = self.name_code.replace('_', ' ').title()
        male_first_set = set()
        female_first_set = set()
        last_set = set()
        for culture in cultures:
            male_first_set.update(culture.male_common_first_names)
            female_first_set.update(culture.female_common_first_names)
            last_set.update(culture.common_last_names)
        self.male_common_first_names = sorted(list(male_first_set))
        self.female_common_first_names = sorted(list(female_first_set))
        self.common_last_names = sorted(list(last_set))
        flattened_ethnicities = [ethnicity for culture in cultures for ethnicity in culture.ethnicities]
        ethnicity_counts = Counter(flattened_ethnicities)
        self.ethnicities = [ethnicity_counts.most_common(1)[0][0]]

    def __str__(self) -> str:
        return self.name
    
def get_heritages(cultures):
    heritage_dict = {}
    for culture in cultures:
        if culture.heritage not in heritage_dict:
            heritage_dict[culture.heritage] = []
        heritage_dict[culture.heritage].append(culture)
    heritages = [Heritage(key, value) for key, value in heritage_dict.items()]
    # correcting the ethnicities for southeast asian and north asian
    {x.code : x for x in heritages}["southeast_asian_heritage"].ethnicities = ["1 = south_east_asian"]
    {x.code : x for x in heritages}["north_asian_heritage"].ethnicities = ["1 = circumpolar"]
    return heritages
