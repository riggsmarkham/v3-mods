"""Hand-curated data for the diaspora culture generator.

Heritage groups are written by their suffix: 'african' means heritage_group_african.
"""

# Where to look for the game when --game-dir isn't given (the folder that holds `common`).
DEFAULT_GAME_DIRS = [
    r"C:\Program Files (x86)\Steam\steamapps\common\Victoria 3\game",
    r"D:\SteamLibrary\steamapps\common\Victoria 3\game",
    "~/.steam/steam/steamapps/common/Victoria 3/game",
    "~/Library/Application Support/Steam/steamapps/common/Victoria 3/game",
]

# Heritage groups that never get diaspora cultures.
EXCLUDED_HERITAGE_GROUPS = {'heritage_group_promethean'}  # the Halloween event culture

# Country types that never receive immigrant communities worth a diaspora culture.
EXCLUDED_COUNTRY_TYPES = {'decentralized'}

# The heritage trait each group's diaspora cultures get. Groups not listed here get a new
# trait called heritage_<group>_diaspora, which the generator defines in the mod.
DIASPORA_HERITAGES = {
    'african': 'heritage_african_diaspora',  # vanilla, used by afro_american and friends
}

# Cultures with these heritages don't contribute names to their group's name pool:
# their names come from a colonial language (afro_american has English names, etc.).
NAME_POOL_EXCLUDED_HERITAGES = {
    'heritage_african_diaspora',
}

# Ethnicity for each group's diaspora cultures. Groups not listed use the ethnicity that is
# most common among the group's vanilla cultures.
ETHNICITY_OVERRIDES = {
    'southeast_asian': 'south_east_asian',
    'north_asian': 'circumpolar',
}

# Heritages of cultures descended from settlers, slaves or other migrants (yankee, boer,
# afro_american, ...). A heritage group counts as native to the strategic regions where its
# cultures have homelands, and a country gets no diaspora culture for a group native to its
# capital's region: those people are a local minority, not immigrants (Native Americans in
# the US, Armenians and Greeks in the Ottoman Empire). These heritages don't count, or the
# Americas would be native European and African land.
MIGRANT_HERITAGES = {
    'heritage_african_diaspora',
    'heritage_african_settler',
    'heritage_latin_american_settler',
    'heritage_north_american_settler',
    'heritage_oceanic_settler',
}

# Homelands that settlers of other heritages founded, by culture -> strategic regions. These
# don't make the culture's group native to the region either.
SETTLER_HOMELANDS = {
    'australian': ['region_oceania'],  # heritage_british
    'british': ['region_la_plata'],    # the Falklands
    'russian': ['region_siberia', 'region_northeast_asia'],
}

# Nations: cultures whose countries all share one culture set, by display name -> cultures
# (the first is the set's source culture). A country joins a nation's set if all its primary
# cultures belong to the nation, or, if it has several and isn't a formable country, if its
# first-listed one does. The game's formable countries whose cultures share a language and a
# heritage are nations too (German, Italian, Scandinavian, British, American, Arab), so these
# are only what the game's data doesn't show, and new names for single cultures.
NATIONS = {
    "Chinese": ['han', 'hakka', 'min', 'yue'],  # the Chinese formable lists only Han and Manchu
    "Ethiopian": ['amhara', 'oromo', 'tigray'],  # three languages
    "Brazilian": ['brazilian', 'paulista', 'sulista', 'nordestino', 'amazonic'],  # no formable lists the regional cultures
    "Arab": ['bedouin', 'mashriqi', 'misri', 'yemenite'],  # the Arab formable, but based on bedouin
    "Afghan": ['pashtun'],
    "Canadian": ['anglo_canadian'],
    "Québécois": ['franco_canadian'],
    "West Indian": ['afro_caribbean'],
    "Liberian": ['afro_american'],
    "Haitian": ['afro_antillean'],
}

# Formable countries whose cultures share a language and a heritage, but which unite
# separate nations.
NOT_NATIONS = {
    'FND',  # the Andean federation: Gran Colombia's and Peru-Bolivia's cultures
    'CZH',  # Czechoslovakia: Czechs and Slovaks keep their own sets
}

# Countries with several primary cultures that get a set of their own, named after them,
# instead of joining the set of their first-listed culture.
OWN_SETS = {
    'BEL',  # Belgian, not Flemish
    'LUX',  # Luxembourgish, not Walloon
}

# Sets for particular countries rather than cultures, by display name -> the culture they are
# based on. ADDITIONAL_ASSIGNMENTS puts countries in them.
ADDITIONAL_CULTURE_SETS = {
    "Indian": "marathi",
    "Indonesian": "javan",
    "Turtle Islander": "iroquoian",
    "Mongo": "mongo",
    "Siberian": "yakut",  # 1.15 removed the generic siberian culture
}

# Countries placed in a set by hand, by set code. A code that isn't a set yet but is a culture
# becomes a set based on that culture.
ADDITIONAL_ASSIGNMENTS = {
    "indian": ['BHT', 'HND'],
    "indonesian": ['IDN'],
    "chinese": ['CHI', 'HNA', 'AHU', 'ZHI', 'SHN', 'GUI', 'GNG', 'SIH',
                'SHA', 'XIB', 'TPG', 'LAN', 'FRS', 'YUE'],  # all han_chinese cultures
    "quebecois": ['QUE'],
    "arab": ['ARA', 'EOT', 'EGY', 'IRQ', 'SYR', 'LEB', 'PAL', 'ABU',
             'HDJ', 'NEJ', 'OMA', 'JAB', 'BHN', 'MAH', 'KAT', 'LAH',
             'YEM', 'ZAI', 'ARB'],
    "west_indian": ['WIN', 'JAM', 'BAH'],
    "liberian": ['LIB'],
    "haitian": ['HAI'],
    "turtle_islander": ['TIS'],
    "mongo": ['BOB', 'BNG'],
    "german": ['PRU', 'WES', 'POM', 'ANH', 'BRA', 'BRE', 'DZG', 'FRM',
               'HAM', 'HAN', 'HES', 'HOL', 'LUB', 'MEC', 'NAS', 'OLD',
               'SAX', 'NGF', 'COB', 'MEI', 'WEI', 'SCW', 'HEK', 'LIP',
               'SCM', 'MST', 'WLD', 'RHE', 'AUS', 'BAD', 'BAV', 'WUR',
               'SGF', 'HOH', 'SCH', 'HRE', 'RHN'],  # maybe remove HRE
    "british": ['ENG', 'COL', 'BIC', 'CNW', 'SCO', 'ULS', 'SAF',
                'SIL'],  # Sierra Leone is a British colony in 1.15
    "scandinavian": ['SWE', 'SCN', 'NOR', 'JAN', 'DEN', 'GRN', 'ICL'],
    "italian": ['LOM', 'LUC', 'MOD', 'PAP', 'PAR', 'SAR', 'TRE', 'TUS',
                'VEN', 'RSM', 'SIC'],
    "american": ['CSA', 'FSA', 'CAL', 'DES', 'TEX', 'NEN', 'ORG', 'UOM',
                 'NCR', 'SCR', 'CLI', 'GRG', 'FLR', 'ASA', 'SEQ'],
    "canadian": ['NEW', 'HBC', 'ONT', 'NBS', 'NVS'],
    "ethiopian": ['SHW', 'TGR', 'GJM', 'BGM', 'WLO', 'BRN', 'WLG',
                  'HAR'],  # Harar is Amhara in 1.15
    "sidama": ['KFA'],
    "brazilian": ['MNG', 'PRA', 'BHI', 'EQT', 'PAU', 'PNI', 'CTR', 'AGJ'],
    "maghrebi": ['MGB', 'ALD', 'CON', 'MAS', 'MOR', 'TRZ', 'OUA'],  # SAH, TUG, AIT are only berber
    "caribeno": ['DOM'],
    "romanian": ['TRS'],
    "russian": ['DON'],
    "czech": ['CZH'],
    "dutch": ['UNL'],
    "polish": ['PLC'],
    "ukrainian": ['GAL'],
    "siberian": ['SIB', 'FER'],
    "thai": ['CMI'],
    "japanese": ['EZO'],
    "platinean": ['PRG'],
    "bornean": ['KLT'],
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
    "uzbek": ['KUN', 'MAI'],
}

# Exceptions: (countries, heritage group, culture).
#   countries is a list of tags or a set code (meaning every country in that set).
#   culture None: those countries get no diaspora culture for the group.
#   culture 'x': those countries use the existing culture x for the group, active from the start.
# Exceptions for specific tags win over set-wide ones. Countries never get a diaspora culture for
# their own primary cultures' heritage groups, or for a group native to their capital's region
# (see MIGRANT_HERITAGES), so neither needs listing here; an exception naming a culture still
# applies to a native group.
EXCEPTIONS = [
    # The peoples of the Russian Empire and the Caucasus live in their own homelands
    ('russian', 'central_asian', None),
    ('russian', 'north_asian', None),
    ('north_caucasian', 'central_asian', None),
    (['CHC', 'BKR', 'CHV', 'MRI', 'MRD', 'UDM'], 'central_asian', None),
    (['CHC'], 'middle_eastern', None),
    # Hill peoples living just outside their homelands, in a neighbouring strategic region:
    # the Miao in Vietnam, the Kachin and Naga in Tibet
    (['DAI'], 'east_asian', None),
    (['TIB'], 'southeast_asian', None),
    # Existing vanilla diaspora cultures
    (['ASA', 'SEQ'], 'european', 'dixie'),
    (['AGJ'], 'european', 'brazilian'),
    ('american', 'african', 'afro_american'),
    ('brazilian', 'african', 'afro_brazilian'),
    ('caribeno', 'african', 'afro_caribeno'),
    ('maghrebi', 'african', 'haratin'),
    # ('haratin', 'middle_eastern', 'bidan') doesn't apply: the only Haratin countries are decentralized
]
