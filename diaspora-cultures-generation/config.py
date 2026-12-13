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

# ===== Which pops count as immigrants =========================================================

# Cultures with these heritages never assimilate into a diaspora culture, and don't count toward
# one. A heritage group made up only of such cultures gets no diaspora cultures of its own, and
# countries whose primary cultures are in it get no culture set.
UNASSIMILATED_HERITAGES = {
    'heritage_ashkenazi',  # the Jewish diasporas, which kept their identity wherever they lived
    'heritage_sephardic',
    'heritage_promethean',  # the Halloween event culture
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
    'pathan': ['region_north_india'],  # the Rohilla, Pashtuns settled in India
}

# ===== Which countries share a culture set ====================================================

# Country types that never receive immigrant communities worth a diaspora culture.
EXCLUDED_COUNTRY_TYPES = {'decentralized'}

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
    'HND',  # the Indian Union, not Marathi
    'TIS',  # Turtle Islander, not Cherokee
    'SIB',  # Siberian, not Yakut
}

# The culture a set is based on, by set code, where it isn't the first-listed culture of its
# countries or nation. The diaspora cultures take their language, religion, traditions and half
# their names from it.
SET_SOURCE_CULTURES = {
    'indian': 'marathi',
    'indonesian': 'javan',
    'turtle_islander': 'iroquoian',
    'arab': 'bedouin',  # the Arab formable's set, based on mashriqi otherwise
}

# Countries placed in a set by hand, by set code, where the rules above put them elsewhere. A
# code that isn't a set yet but is a culture becomes a set based on that culture. The generator
# warns about entries that change nothing.
ADDITIONAL_ASSIGNMENTS = {
    "siberian": ['FER'],  # the Far East, with Siberia
    # a nation that not all the country's cultures belong to
    "german": ['HRE'],  # maybe remove HRE
    "american": ['ASA', 'SEQ'],  # New Africa and Sequoyah
    "brazilian": ['AGJ'],  # New Angola
    "maghrebi": ['ALD'],
    "czech": ['CZH'],
    "polish": ['PLC'],
    # the main culture isn't listed first
    "romanian": ['TRS'],
    "ukrainian": ['GAL'],
    "japanese": ['EZO'],
    # named after their main culture rather than the country
    "mande": ['BRG'],
    "lacustrine_bantu": ['KRG'],
}

# ===== Which culture a set uses for each heritage group =======================================

# Sets built on a culture with one of these heritages use, for each heritage group, the vanilla
# culture with that group's diaspora heritage that speaks their language, if there is exactly one:
# afro_caribeno for Spanish America, afro_brazilian for Brazil. It is active from the start, like
# an exception naming a culture.
VANILLA_DIASPORA_SET_HERITAGES = {'heritage_latin_american_settler'}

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
    # Peoples living just outside their homelands, in a neighbouring strategic region: the Miao
    # in Vietnam, the Kachin and Naga in Tibet, the Pashtuns in Punjab
    (['DAI'], 'east_asian', None),
    (['TIB'], 'southeast_asian', None),
    ('panjabi', 'middle_eastern', None),
    # Existing vanilla diaspora cultures
    (['ASA', 'SEQ'], 'european', 'dixie'),
    (['AGJ'], 'european', 'brazilian'),
    ('american', 'african', 'afro_american'),
]
