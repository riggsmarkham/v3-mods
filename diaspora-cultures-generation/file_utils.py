import re
import unicodedata
from pathlib import Path


def to_ascii(text):
    """Strip accents and drop anything else that isn't ASCII (for codes and comments)."""
    normalized = unicodedata.normalize('NFKD', text)
    return normalized.encode('ascii', 'ignore').decode('ascii')


def name_to_code(name):
    code = to_ascii(name).lower()
    code = re.sub(r"[\s\-]+", '_', code)
    return re.sub(r"[^a-z0-9_]", '', code)


_LOC_LINE = re.compile(r'^\s*([\w.\-]+):\d*\s*"(.*)"\s*(?:#.*)?$')
_LOC_REFERENCE = re.compile(r'\$([\w.\-]+)\$')


def load_localization(localization_dir, priority_files=()):
    """Read every English .yml under the folder into one key -> text dict,
    resolving simple $KEY$ references. Files named in priority_files win
    when a key is defined more than once."""
    entries = {}
    paths = sorted(Path(localization_dir).rglob('*.yml'),
                   key=lambda p: (p.name not in priority_files, str(p)))
    for path in paths:
        with open(path, 'r', encoding='utf-8-sig') as file:
            for line in file:
                match = _LOC_LINE.match(line)
                if match and match.group(1) not in entries:
                    entries[match.group(1)] = match.group(2)

    def resolve(text, depth=0):
        if depth > 5:
            return text
        return _LOC_REFERENCE.sub(
            lambda m: resolve(entries[m.group(1)], depth + 1) if m.group(1) in entries else m.group(0),
            text)

    return {key: resolve(text) for key, text in entries.items()}


def write_text(path, text):
    """Write a game file: UTF-8 with BOM, as the game expects."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8-sig', newline='\n') as file:
        file.write(text)
