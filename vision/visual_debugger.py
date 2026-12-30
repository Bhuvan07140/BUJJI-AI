import re

from vision.visual_reasoning import VisualReasoning


class VisualDebugger:

    def __init__(self, brain):

        self.visual = VisualReasoning(brain)

        print("[VISUAL DEBUGGER] Ready.")

    def analyze(self):

        question = (
            "Inspect the visible screen for software errors. "
            "Prioritize actual OCR text and application metadata "
            "over uncertain visual descriptions. "
            "Do not assume an error exists. "
            "If no clear error is visible, say so. "
            "If an error is visible, provide four short sections: "
            "1. Detected error. "
            "2. Likely cause. "
            "3. Suggested solution. "
            "4. Verification step. "
            "Do not invent filenames, line numbers or commands. "
            "Do not execute anything. "
            "Keep the answer under 150 words."
        )

        result = self.visual.analyze(question)

        if not result.get("success"):
            return result

        return {
            "success": True,
            "analysis": result["answer"],
            "application": result.get("application", {}),
            "duration_seconds": result.get(
                "duration_seconds"
            ),
            "automatic_execution": False
        }

    def handle(self, request):

        text = request.casefold().strip().rstrip(".!?")

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text
        )

        commands = {
            "what error is showing",
            "check my screen for errors",
            "help me fix this error",
            "explain this error",
            "debug my screen",
            "what is wrong with my code",
            "look at my screen and fix this error"
        }

        if text not in commands:
            return None

        result = self.analyze()

        if not result.get("success"):

            print("[VISUAL DEBUG ERROR]", result)

            return (
                "Sorry Ram, I couldn't analyze "
                "the visible error."
            )

        print("\n=== BUJJI DEBUGGING ANALYSIS ===")
        print(result["analysis"])

        print(
            "\n[DEBUG TIME]",
            result["duration_seconds"]
        )

        return (
            "Ram, I have analyzed your screen. "
            "My suggested solution is displayed "
            "in the terminal."
        )
