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