import re

def files_to_elements(filelist):
    elements = []
    for filename in filelist:
        with open(filename, 'r') as file:
            elements.extend(string_to_elements(file.read()))
    return elements

def string_to_elements(input):
    elements = []
    opening = [i.start() for i in re.finditer(r'\w+\s*=[^}{]*{', input)]
    closing = [i.start() for i in re.finditer('}', input)]
    oi = 0
    ci = 0
    while (oi < len(opening) and ci < len(closing)):
        start_index = opening[oi]
        end_index = -1
        balance = 1
        oi += 1
        while end_index == -1:
            if oi < len(opening) and opening[oi] < closing[ci]:
                balance += 1
                oi += 1
            else:
                balance -= 1
                if balance == 0:
                    end_index = closing[ci]
                ci += 1
        elements.append(input[start_index:end_index+1])
    return elements

def convert_to_ascii(name):
    ascii_equivalents = {
        "ñ": "n",
        "é": "e",
        "á": "a",
        "ç": "c",
        "ā": "a"
        # Add more mappings as needed
    }
    ascii_string = name
    for utf8_char, ascii_char in ascii_equivalents.items():
        ascii_string = ascii_string.replace(utf8_char, ascii_char)
    return ascii_string
