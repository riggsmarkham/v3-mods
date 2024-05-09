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
