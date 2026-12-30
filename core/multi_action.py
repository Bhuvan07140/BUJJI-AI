import re

from core.local_calculator import calculate


class MultiActionEngine:

    def parse(self, request):

        match = re.fullmatch(
            r"open\s+(?:the\s+)?calculator\s+"
            r"and\s+(.+)",
            request.strip(),
            flags=re.IGNORECASE
        )

        if not match:
            return None

        expression = match.group(1)

        expression = re.sub(
            r"(?<=\d)\s*[xX]\s*(?=-?\d)",
            "*",
            expression
        )

        result = calculate(expression)

        if result is None:
            return {
                "success": False,
                "error": "Calculation could not be understood."
            }

        return result
