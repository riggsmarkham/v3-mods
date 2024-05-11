import re
import file_utils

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

    def __repr__(self):
        return self.code

    def file_format(self, only_ascii) -> str:
        lines = []
        first_line = f"{self.code} = {{"
        if self.name or self.tags:
            first_line += ' #'
        if self.name:
            first_line += ' ' + (self.name if not only_ascii else file_utils.convert_to_ascii(self.name))
        if self.tags:
            first_line += ' (' + ' '.join(sorted(self.tags)) + ')'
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

def files_to_culture_dict(filelist):
    elements = file_utils.files_to_elements(filelist)
    culture_dict = dict()
    for element in elements:
        culture = Culture(element)
        culture_dict[culture.code] = culture
    return culture_dict

def files_to_culture_list(filelist):
    elements = file_utils.files_to_elements(filelist)
    culture_list = []
    for i in range(len(elements)):
        culture_list.append(Culture(elements[i]))
        if i % 100 == 0:
            print(i)
    return culture_list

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

def get_cultures(culture_files, culture_name_files):
    culture_name_dict = {}
    pattern = r'([\w-]+):.*?"(.+?)"'
    for filename in culture_name_files:
        with open(filename, 'r', encoding="utf-8") as file:
            data = file.read()
            matches = re.finditer(pattern, data)
            for match in matches:
                culture_name_dict[match.group(1)] = match.group(2)
    elements = file_utils.files_to_elements(culture_files)
    cultures = [Culture(element) for element in elements]
    for parsed_culture in cultures:
        if parsed_culture.code in culture_name_dict:
            parsed_culture.name = culture_name_dict[parsed_culture.code]
    return cultures
