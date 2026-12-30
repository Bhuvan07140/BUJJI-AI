import re


def extract_email_number(request):

    text = request.casefold().strip().rstrip(".!?")

    ordinals = {
        "first": 1,
        "second": 2,
        "third": 3,
        "fourth": 4,
        "fifth": 5,
        "sixth": 6,
        "seventh": 7,
        "eighth": 8,
        "ninth": 9,
        "tenth": 10
    }

    match = re.fullmatch(
        r"read (?:my |the )?([a-z]+) email",
        text
    )

    if match:

        return ordinals.get(match.group(1))

    match = re.fullmatch(
        r"read (?:my |the )?email(?: number)? ([1-9][0-9]*)",
        text
    )

    if match:

        return int(match.group(1))

    return None
