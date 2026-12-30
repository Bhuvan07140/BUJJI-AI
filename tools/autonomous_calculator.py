import ast
import operator
import re
import time
from decimal import Decimal, InvalidOperation

from pywinauto import Desktop

from tools.desktop_tools import find_window
from tools.system_tools import open_application


class AutonomousCalculator:

    BUTTONS = {
        "0": "num0Button",
        "1": "num1Button",
        "2": "num2Button",
        "3": "num3Button",
        "4": "num4Button",
        "5": "num5Button",
        "6": "num6Button",
        "7": "num7Button",
        "8": "num8Button",
        "9": "num9Button",
        "+": "plusButton",
        "-": "minusButton",
        "*": "multiplyButton",
        "/": "divideButton",
        ".": "decimalSeparatorButton",
        "=": "equalButton",
        "clear": "clearButton"
    }

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv
    }

    def get_window(self):

        matches = find_window(
            "Calculator"
        ).get("matches", [])

        if not matches:

            result = open_application("calculator")

            if not result.get("success"):
                raise RuntimeError(
                    "Calculator could not be launched."
                )

            for _ in range(20):

                time.sleep(0.25)

                matches = find_window(
                    "Calculator"
                ).get("matches", [])

                if matches:
                    break

        if len(matches) != 1:

            raise RuntimeError(
                "Please keep exactly one Calculator window open."
            )

        return Desktop(
            backend="uia"
        ).window(
            handle=matches[0]["window_id"]
        )

    def validate_expression(self, expression):

        expression = (
            expression.strip()
            .replace("×", "*")
            .replace("÷", "/")
            .replace(" ", "")
        )

        if not re.fullmatch(
            r"\d{1,10}(?:\.\d{1,6})?[+\-*/]"
            r"\d{1,10}(?:\.\d{1,6})?",
            expression
        ):

            raise ValueError(
                "Currently supports two numbers "
                "and one arithmetic operator."
            )

        tree = ast.parse(
            expression,
            mode="eval"
        ).body

        if not isinstance(tree, ast.BinOp):
            raise ValueError("Invalid expression.")

        if type(tree.op) not in self.OPERATORS:
            raise ValueError("Unsupported operator.")

        parts = re.fullmatch(
            r"(\d+(?:\.\d+)?)([+\-*/])"
            r"(\d+(?:\.\d+)?)",
            expression
        )

        left = Decimal(parts.group(1))
        right = Decimal(parts.group(3))

        expected = self.OPERATORS[type(tree.op)](
            left,
            right
        )

        return expression, expected

    def press(self, window, symbol):

        automation_id = self.BUTTONS[symbol]

        controls = [
            control
            for control in window.descendants(
                control_type="Button"
            )
            if control.element_info.automation_id
            == automation_id
            and control.is_visible()
            and control.is_enabled()
        ]

        if len(controls) != 1:

            raise RuntimeError(
                f"Calculator control unavailable: {symbol}"
            )

        controls[0].invoke()

        time.sleep(0.08)

    def read_display(self, window):

        controls = [
            control
            for control in window.descendants()
            if control.element_info.automation_id
            == "CalculatorResults"
            and control.is_visible()
        ]

        if len(controls) != 1:
            raise RuntimeError(
                "Calculator display could not be identified."
            )

        raw = controls[0].element_info.name

        cleaned = re.sub(
            r"^Display is\s*",
            "",
            raw,
            flags=re.IGNORECASE
        )

        cleaned = (
            cleaned.strip()
            .replace(",", "")
            .replace("−", "-")
        )

        return cleaned

    def calculate(self, expression):

        started = time.perf_counter()

        try:

            expression, expected = (
                self.validate_expression(expression)
            )

            print("[OBJECTIVE]", expression)

            window = self.get_window()

            print("[OBSERVE] Calculator identified.")

            # Verify all required buttons before changing
            # the Calculator state.
            required = set(expression) | {"clear", "="}

            for symbol in required:

                matches = [
                    control
                    for control in window.descendants(
                        control_type="Button"
                    )
                    if control.element_info.automation_id
                    == self.BUTTONS[symbol]
                    and control.is_visible()
                    and control.is_enabled()
                ]

                if len(matches) != 1:
                    raise RuntimeError(
                        f"Required button unavailable: {symbol}"
                    )

            self.press(window, "clear")

            for symbol in expression:

                print("[ACTION]", symbol)
                self.press(window, symbol)

            self.press(window, "=")

            time.sleep(0.4)

            display = self.read_display(window)

            try:

                actual = Decimal(display)

                tolerance = max(
                    Decimal("0.000000000001"),
                    abs(expected) * Decimal("0.000000000001")
                )

                verified = (
                    abs(actual - expected) <= tolerance
                )

            except InvalidOperation:

                verified = False

            return {
                "success": verified,
                "expression": expression,
                "display": display,
                "expected": str(expected),
                "result_verified": verified,
                "elapsed_seconds": round(
                    time.perf_counter() - started, 2
                )
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }


def calculate_in_app(expression):

    return AutonomousCalculator().calculate(
        expression
    )
