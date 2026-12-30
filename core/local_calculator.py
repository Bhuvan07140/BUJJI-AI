import re
import operator
from decimal import Decimal, localcontext

from core.math_parser import extract_expression


OPERATORS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv
}


def calculate(request):

    expression = extract_expression(request)

    if expression is None:
        return None

    match = re.fullmatch(
        r"(-?\d+(?:\.\d+)?)([+\-*/])(-?\d+(?:\.\d+)?)",
        expression
    )

    if not match:
        return None

    first, symbol, second = match.groups()

    try:

        with localcontext() as context:

            context.prec = 28

            result = OPERATORS[symbol](
                Decimal(first),
                Decimal(second)
            )

        answer = format(result, "f")

        if "." in answer:
            answer = answer.rstrip("0").rstrip(".")

        return {
            "success": True,
            "expression": expression,
            "answer": answer
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
