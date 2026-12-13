"""Static checks of the Diaspora Cultures mod against the installed game: every file parses,
every culture, trait, modifier, scripted effect, trigger and value the mod uses exists, and
parameterized effects get their parameters. It can't run the game's script; check error.log
for that.

Usage (from the repository root, after running culture_creator.py):
    python diaspora-cultures-generation/validate_mod.py [--game-dir PATH]
"""
import argparse
import re
import sys
from pathlib import Path

import pdx_parser
from culture_creator import MOD_DIR, find_game_dir

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument('--game-dir', help="Victoria 3's `game` folder")
GAME = find_game_dir(parser.parse_args().game_dir)
MOD = MOD_DIR

errors = []
def err(msg):
    errors.append(msg)

def top_keys(folder, pattern='*.txt'):
    keys = {}
    for p in sorted(Path(folder).glob(pattern)):
        try:
            for k, _, v in pdx_parser.parse_file(p).pairs():
                keys[k] = v
        except Exception as e:
            err(f"parse error in {p}: {e}")
    return keys

# 1. every mod file parses, has a BOM
for p in MOD.rglob('*'):
    if p.suffix in ('.txt', '.yml'):
        raw = p.read_bytes()
        if not raw.startswith(b'\xef\xbb\xbf'):
            err(f"missing BOM: {p}")
        if p.suffix == '.txt':
            try:
                pdx_parser.parse_file(p)
            except Exception as e:
                err(f"parse error in {p}: {e}")

# vanilla databases
v = lambda sub: GAME / 'common' / sub
vanilla_cultures = top_keys(v('cultures'))
mod_cultures = top_keys(MOD / 'common/cultures')
all_cultures = set(vanilla_cultures) | set(mod_cultures)
traits = {**top_keys(v('discrimination_traits')), **top_keys(MOD / 'common/discrimination_traits')}
trait_groups = top_keys(v('discrimination_trait_groups'))
religions = top_keys(v('religions'))
graphics = top_keys(v('culture_graphics'))
ethnicities = set()
for p in v('ethnicities').glob('*.txt'):
    ethnicities.update(k for k, _, val in pdx_parser.parse_file(p).pairs() if isinstance(val, pdx_parser.Block))
goods = top_keys(v('goods'))

def loc_keys(folder):
    keys = {}
    for p in Path(folder).rglob('*.yml'):
        for line in p.read_text(encoding='utf-8-sig').splitlines():
            m = re.match(r'^\s*([\w.\-]+):\d*\s*"(.*)"\s*$', line)
            if m:
                keys[m.group(1)] = m.group(2)
    return keys
mod_loc = loc_keys(MOD / 'localization')
vanilla_loc = loc_keys(GAME / 'localization/english')

# 2. generated cultures reference valid data and have localization
for code, block in mod_cultures.items():
    h = block.get('heritage')
    if traits.get(h) is None or traits[h].get('type') != 'heritage':
        err(f"{code}: bad heritage {h}")
    lang = block.get('language')
    if traits.get(lang) is None or traits[lang].get('type') != 'language':
        err(f"{code}: bad language {lang}")
    for t in block.get_list('traditions'):
        if traits.get(t) is None or traits[t].get('type') != 'tradition':
            err(f"{code}: bad tradition {t}")
    if block.get('religion') not in religions:
        err(f"{code}: bad religion {block.get('religion')}")
    if block.get('graphics') not in graphics:
        err(f"{code}: bad graphics {block.get('graphics')}")
    for g in block.get_list('obsessions') + block.get_list('taboos'):
        if g not in goods:
            err(f"{code}: bad goods {g}")
    for _, _, e in block.get('ethnicities').pairs():
        if e not in ethnicities:
            err(f"{code}: bad ethnicity {e}")
    for key in ('male_common_first_names', 'female_common_first_names', 'common_last_names'):
        if not block.get_list(key):
            err(f"{code}: empty {key}")
    if code not in mod_loc:
        err(f"{code}: no localization")
    if code in vanilla_cultures:
        err(f"{code}: clashes with a vanilla culture")
for k, block in top_keys(MOD / 'common/discrimination_traits').items():
    if block.get('trait_group') not in trait_groups:
        err(f"{k}: bad trait group")
    if k not in mod_loc:
        err(f"{k}: no localization")

# 3. per-culture modifiers exist for every mod culture
mtypes = top_keys(MOD / 'common/modifier_type_definitions')
smods = top_keys(MOD / 'common/static_modifiers')
for code in mod_cultures:
    for t in (f"country_{code}_cultural_acceptance_add", f"country_fervor_target_{code}_add", f"state_{code}_standard_of_living_add"):
        if t not in mtypes:
            err(f"missing modifier type {t}")
    for s in ("cultural_acceptance_modifier", "fervor_target_modifier", "standard_of_living_modifier"):
        for sign in ("positive", "negative"):
            if f"{code}_{s}_{sign}" not in smods:
                err(f"missing static modifier {code}_{s}_{sign}")
for name, block in smods.items():
    for k in block.keys():
        if k != 'icon' and k not in mtypes:
            err(f"static modifier {name} uses unknown modifier {k}")

# 4. cu: references in mod script all exist
script_text = ''
for p in MOD.rglob('*.txt'):
    if 'cultures' in p.parts or 'static_modifiers' in p.parts or 'modifier_type_definitions' in p.parts:
        continue
    script_text += p.read_text(encoding='utf-8-sig') + '\n'
for c in sorted(set(re.findall(r'\bcu:(\w+)', script_text))):
    if c not in all_cultures:
        err(f"unknown culture cu:{c}")

# 5. every diaspora_* effect/trigger/value used is defined, after expanding $GROUP$
effects = top_keys(MOD / 'common/scripted_effects')
triggers = top_keys(MOD / 'common/scripted_triggers')
values = top_keys(MOD / 'common/script_values')
# the heritage groups the mod has diaspora cultures for, as the generated dispatch lists them
groups = sorted(set(re.findall(r'diaspora_update_group = \{ GROUP = (\w+) \}',
                               (MOD / 'common/scripted_effects/diaspora_group_effects.txt').read_text(encoding='utf-8-sig'))))
defined = set(effects) | set(triggers) | set(values)
expanded = ""
for g in groups:
    expanded += script_text.replace('$GROUP$', g)
variables_set = set(re.findall(r'set_variable = \{ name = (\w+)', expanded)) | set(re.findall(r'set_variable = (\w+)\b', expanded))
saved_scopes = set(re.findall(r'save_(?:temporary_)?scope_as = (\w+)', expanded))
variable_lists = set(re.findall(r'(?:add_to|is_target_in)_(?:global_)?variable_list = \{ name = (\w+)', expanded))
for name in set(re.findall(r'scope:(diaspora_\w+)', expanded)) - saved_scopes:
    err(f"scope:{name} is used but never saved")
# parameterized effects/triggers are called with every parameter they use
for path in list((MOD / 'common/scripted_effects').glob('*.txt')) + list((MOD / 'common/scripted_triggers').glob('*.txt')):
    text = path.read_text(encoding='utf-8-sig')
    for m in re.finditer(r'^(\w+) = \{(.*?)^\}', text, re.S | re.M):
        params = set(re.findall(r'\$(\w+)\$', m.group(2)))
        if not params:
            continue
        for call in re.finditer(r'\b' + m.group(1) + r' = (\{[^{}]*\}|yes|no)', script_text):
            if call.start() == 0 or script_text[call.start() - 1] == '\n':
                continue  # the definition itself
            missing = {x for x in params if not re.search(r'\b' + x + r' =', call.group(1))}
            if missing:
                err(f"{m.group(1)} called without {sorted(missing)}: {call.group(0)}")
for ident in sorted(set(re.findall(r'\b(diaspora_\w+)', expanded))):
    if '$' in ident:
        continue
    if ident in defined or ident in variables_set or ident in saved_scopes or ident in variable_lists:
        continue
    if re.match(r'diaspora_spawning(\.\d+)?$', ident) or ident in ('diaspora_on_monthly_pulse_country', 'diaspora_on_yearly_pulse_country'):
        continue
    if re.match(r'diaspora_(' + '|'.join(groups) + r')(_active)?$', ident):
        continue
    err(f"undefined identifier {ident}")

# 6. heritage groups used in scripts exist
for g in set(re.findall(r'heritage_group_(\w+)', expanded)):
    if f'heritage_group_{g}' not in trait_groups and '$' not in g:
        err(f"unknown heritage group heritage_group_{g}")

# 7b. every language has every key the English localization has
english_keys = set(loc_keys(MOD / 'localization/english'))
for folder in sorted(p for p in (MOD / 'localization').iterdir() if p.is_dir() and p.name != 'english'):
    missing = english_keys - set(loc_keys(folder))
    if missing:
        err(f"localization/{folder.name} lacks {len(missing)} keys, such as {sorted(missing)[0]}")
    for path in folder.glob('*.yml'):
        first = path.read_text(encoding='utf-8-sig').splitlines()[0].strip()
        if first != f'l_{folder.name}:' or not path.name.endswith(f'_l_{folder.name}.yml'):
            err(f"{path.name} doesn't declare {folder.name}")

# 7. event loc
ev = (MOD / 'events/diaspora/diaspora_spawning.txt').read_text(encoding='utf-8-sig')
for key in re.findall(r'(?:title|desc|flavor|name) = ([\w.]+)', ev):
    if key not in mod_loc and key not in vanilla_loc:
        err(f"event loc key {key} missing")

# 8. on_actions referenced exist
oa = top_keys(MOD / 'common/on_actions')
for name, block in oa.items():
    for sub in block.get_list('on_actions'):
        if sub not in oa:
            err(f"on_action {sub} not defined")

print(f"{len(mod_cultures)} cultures, {len(effects)} effects, {len(triggers)} triggers, {len(values)} values checked")
print(f"groups: {groups}")
for e in errors[:60]:
    print("ERROR:", e)
print(f"{len(errors)} errors")
sys.exit(1 if errors else 0)
