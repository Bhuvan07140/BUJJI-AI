import time
import pyautogui


class GestureActions:

    def __init__(self):

        self.enabled = False
        self.cooldown = 2.0
        self.last_action = float("-inf")
        self.latched = False
        self.neutral_frames = 0

        pyautogui.FAILSAFE = True

        self.actions = {
            "Thumb_Up": "playpause",
            "Thumb_Down": "volumemute",
            "Pointing_Up": "volumeup",
            "Victory": "volumedown"
        }

        print("[GESTURE ACTIONS] Ready.")
        print("[GESTURE ACTIONS] Initially disabled.")

    def handle(self, gesture, confidence, stable):

        if gesture in {
            "No hand", "None", "Uncertain"
        }:

            self.neutral_frames += 1

            if self.neutral_frames >= 5:
                self.latched = False

            return None

        self.neutral_frames = 0

        if not stable or confidence < 0.80:
            return None

        if gesture == "Closed_Fist":

            self.enabled = False
            self.latched = True

            return "Gesture control disabled."

        if self.latched:
            return None

        if gesture == "Open_Palm":

            self.enabled = True
            self.latched = True

            return "Gesture control enabled."

        if not self.enabled:
            return None

        now = time.monotonic()

        if now - self.last_action < self.cooldown:
            return None

        if gesture == "ILoveYou":

            self.last_action = now
            self.latched = True

            return "Hello Ram! Gesture received."

        key = self.actions.get(gesture)

        if key is None:
            return None

        try:

            pyautogui.press(key)

            self.last_action = now
            self.latched = True

            print("[GESTURE ACTION]", gesture, key)

            return "Media input requested: " + key

        except Exception as error:

            self.enabled = False

            print("[GESTURE ERROR]", str(error))

            return "Gesture control disabled after an error."
