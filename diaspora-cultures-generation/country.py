import pdx_parser


class Country:
    def __init__(self, code, block):
        self.code = code
        self.adj = ''
        self.country_type = block.get('country_type', '')
        self.tier = block.get('tier', '')
        self.cultures = block.get_list('cultures')
        self.capital = block.get('capital', '')
        self.is_dynamic = block.get('dynamic_country_definition') == 'yes'

    def __str__(self):
        return self.code

    def __repr__(self):
        return self.code


def get_countries(country_definitions_dir, localization):
    """Parse every country definition, attaching the English adjective."""
    countries = {}
    for path in sorted(country_definitions_dir.glob('*.txt')):
        block = pdx_parser.parse_file(path)
        for code, _, value in block.pairs():
            if isinstance(value, pdx_parser.Block):
                country = Country(code, value)
                country.adj = localization.get(f'{code}_ADJ', '')
                countries[code] = country
    return countries
