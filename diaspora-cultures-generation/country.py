import re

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
