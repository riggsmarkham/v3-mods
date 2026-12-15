"""A small parser for Paradox (Clausewitz/Jomini) script files.

It understands the subset the generator needs: `key = value`, `key = { ... }`,
bare lists (`{ a b c }`), typed blocks (`color = rgb{ 1 2 3 }`), comparison
operators, quoted strings and `#` comments. Duplicate keys are preserved, and
every block keeps its entries in file order.
"""

import re

_TOKEN = re.compile(r'''
      (?P<ws>\s+)
    | (?P<comment>\#[^\n]*)
    | (?P<string>"(?:[^"\\]|\\.)*")
    | (?P<op><=|>=|!=|\?=|==|=|<|>)
    | (?P<open>\{)
    | (?P<close>\})
    | (?P<word>[^\s{}=<>!?"\#]+)
''', re.VERBOSE)


class Block:
    """An ordered list of entries. Each entry is either a (key, op, value)
    triple or a bare value. A value is a str, a Block or a TypedBlock."""

    def __init__(self):
        self.entries = []

    def pairs(self):
        return [e for e in self.entries if isinstance(e, tuple)]

    def values(self):
        """Bare values of a list block such as `{ a b c }`."""
        return [e for e in self.entries if not isinstance(e, tuple)]

    def get_all(self, key):
        return [v for k, _, v in self.pairs() if k == key]

    def get(self, key, default=None):
        found = self.get_all(key)
        return found[0] if found else default

    def get_list(self, key):
        """All bare values from every `key = { ... }` block (merged)."""
        result = []
        for value in self.get_all(key):
            if isinstance(value, Block):
                result.extend(v for v in value.values() if isinstance(v, str))
        return result

    def keys(self):
        return [k for k, _, _ in self.pairs()]


class TypedBlock:
    """A block prefixed with a type word, like `rgb{ 1 2 3 }`."""

    def __init__(self, kind, block):
        self.kind = kind
        self.block = block


def _tokenize(text):
    pos = 0
    tokens = []
    while pos < len(text):
        match = _TOKEN.match(text, pos)
        if not match:
            raise ValueError(f"Unexpected character {text[pos]!r} at offset {pos}")
        pos = match.end()
        kind = match.lastgroup
        if kind in ('ws', 'comment'):
            continue
        value = match.group()
        if kind == 'string':
            value = value[1:-1]
        tokens.append((kind, value))
    return tokens


def parse(text):
    tokens = _tokenize(text)
    block, index = _parse_block(tokens, 0, top_level=True)
    return block


def parse_file(path):
    with open(path, 'r', encoding='utf-8-sig') as file:
        return parse(file.read())


def _parse_value(tokens, index):
    kind, value = tokens[index]
    if kind == 'open':
        return _parse_block(tokens, index + 1)
    if kind in ('word', 'string'):
        # typed block, e.g. rgb{ ... } or hsv { ... }
        if kind == 'word' and index + 1 < len(tokens) and tokens[index + 1][0] == 'open':
            block, end = _parse_block(tokens, index + 2)
            return TypedBlock(value, block), end
        return value, index + 1
    raise ValueError(f"Unexpected token {value!r} where a value was expected")


def _parse_block(tokens, index, top_level=False):
    block = Block()
    while index < len(tokens):
        kind, value = tokens[index]
        if kind == 'close':
            if top_level:
                # tolerate a stray closing brace at top level, as the game does
                index += 1
                continue
            return block, index + 1
        if kind in ('word', 'string') and index + 1 < len(tokens) and tokens[index + 1][0] == 'op':
            op = tokens[index + 1][1]
            parsed, index = _parse_value(tokens, index + 2)
            block.entries.append((value, op, parsed))
            continue
        parsed, index = _parse_value(tokens, index)
        block.entries.append(parsed)
    if not top_level:
        raise ValueError("Unexpected end of file inside a block")
    return block, index
