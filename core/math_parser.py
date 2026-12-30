import re


def extract_expression(request):

    text = request.strip().casefold()

    text = re.sub(
        r"^(?:(?:hey|hi)\s+)?buj+i+[,!:\s]+",
        "",
        text
    )

    text = re.sub(
        r"^(?:what is|calculate|compute|sum|solve)\s+",
        "",
        text
    )

    text = text.rstrip("?!=").strip()

    replacements = {
        "multiplied by": "*",
        "divided by": "/",
        "plus": "+",
        "minus": "-",
        "times": "*",
        "into": "*",
        "×": "*",
        "÷": "/"
    }

    for word, symbol in replacements.items():

        if word.isascii():

            text = re.sub(
                r"\b" + re.escape(word) + r"\b",
                symbol,
                text
            )

        else:

            text = text.replace(word, symbol)


    # Normalize spoken multiplication symbols.

    text = re.sub(
        r"(?<=\d)\s*[xX]\s*(?=-?\d)",
        "*",
        text
    )

    match = re.fullmatch(
        r"(-?\d+(?:\.\d+)?)\s*"
        r"([+\-*/])\s*"
        r"(-?\d+(?:\.\d+)?)\.?",
        text
    )

    if not match:
        return None

    first, operator, second = match.groups()

    return first + operator + second
