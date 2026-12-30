from core.fast_response import FastResponse
from proactive.briefing_intelligence import BriefingIntelligence
from proactive.schedule_intelligence import ScheduleIntelligence
from proactive.reminder_intelligence import ReminderIntelligence
from proactive.proactive_intelligence import ProactiveIntelligence
from vision.handsfree_camera import HandsFreeCamera
from vision.handsfree_vision import HandsFreeVision
from core.handsfree_gmail import HandsFreeGmail
from core.handsfree_calling import HandsFreeCalling
from core.handsfree_whatsapp import HandsFreeWhatsApp
from core.music_intelligence import MusicIntelligence
from core.operation_intelligence import OperationIntelligence
from core.conversation_context import ConversationContext
from core.memory_intelligence import MemoryIntelligence
from core.handsfree_documents import HandsFreeDocuments
import re

from core.brain import BujjiBrain
from core.wake_word import WakeWordEngine
from core.adaptive_listener import AdaptiveListener
from core.emotional_intelligence import EmotionalIntelligence
from core.math_parser import extract_expression
from core.handsfree_permissions import HandsFreePermissions


class HandsFreeBujji:

    def __init__(self):

        self.brain = BujjiBrain()
        self.fast_response = FastResponse()
        self.reminders = ReminderIntelligence()
        self.schedules = ScheduleIntelligence()
        self.briefing = BriefingIntelligence()

        self.proactive = ProactiveIntelligence(
            speak=lambda text, emotion: self.speak(
                text, emotion
            )
        )


        self.camera_voice = HandsFreeCamera(self.brain)
        self.vision = HandsFreeVision(self.brain)
        self.gmail_voice = HandsFreeGmail(self.brain)

        self.calling_voice = HandsFreeCalling(
            brain=self.brain,
            speak=lambda text, emotion: self.speak(
                text, emotion
            ),
            listen=lambda: self.listener.listen()
        )



        self.whatsapp_voice = HandsFreeWhatsApp(
            speak=lambda text, emotion: self.speak(
                text, emotion
            ),
            listen=lambda: self.listener.listen()
        )


        self.music = MusicIntelligence()
        self.context = ConversationContext(self.brain)
        self.memory_ai = MemoryIntelligence()
        self.operations = OperationIntelligence(self.memory_ai.memory)
        self.documents = HandsFreeDocuments(self.brain)
        self.wake = WakeWordEngine()
        self.listener = AdaptiveListener()
        self.emotion = EmotionalIntelligence(self.brain)

        self.permissions = HandsFreePermissions()

        self.running = True
        self.active = False

    def speak(self, text, emotion="neutral"):

        print("[BUJJI VOICE]", emotion)

        result = self.emotion.voice.speak(
            text,
            emotion
        )

        if not result.get("success"):
            print("[VOICE ERROR]", result.get("error"))

    def clean_command(self, text):

        return re.sub(
            r"^(?:(?:hey|hi)\s+)?"
            r"(?:buj+i+|buddy|budgie|buji)[,!:\s]+",
            "",
            text.strip(),
            flags=re.IGNORECASE
        ).strip()

    def safe_action(self, text):

        if extract_expression(text) is not None:
            return True

        return bool(
            re.fullmatch(
                r"open\s+(calculator|notepad|paint|chrome)",
                text,
                flags=re.IGNORECASE
            )
        )

    def execute(self, command):

        # BUJJI AGENT INTEGRATION

        from intelligence.agent_controller import AgentController

        if not hasattr(self, "agent_controller"):
            self.agent_controller = AgentController()

        agent_reply = self.agent_controller.handle(command)

        if agent_reply is not None:

            print("[AGENT ROUTE]")
            print("Bujji:", agent_reply)

            self.speak(agent_reply, "calm")

            return



        # BUJJI 2.0 CENTRAL INTEGRATION

        from intelligence.central_intelligence import CentralIntelligence

        if not hasattr(self, "central_intelligence"):

            self.central_intelligence = CentralIntelligence()

        understanding = self.central_intelligence.understand(command)

        if not understanding["success"]:

            self.speak(
                understanding["reply"],
                "gentle"
            )

            return

        command = understanding["command"]



        # SMART FILE OPENING

        from core.smart_file_opener import SmartFileOpener

        if not hasattr(self, "smart_files"):
            self.smart_files = SmartFileOpener()

        file_response = self.smart_files.handle(command)

        if file_response is not None:

            print("[SMART FILE ROUTE]")
            print("Bujji:", file_response)

            self.speak(file_response, "calm")

            return



        # BUJJI FAST RESPONSE

        import time

        started = time.perf_counter()

        reply = self.fast_response.handle(command)

        if reply is not None:

            print("[FAST ROUTE]")
            print(
                "[FAST PROCESSING TIME]",
                round(
                    (time.perf_counter() - started) * 1000,
                    3
                ),
                "ms"
            )

            print("Bujji:", reply)

            self.speak(reply, "happy")

            return



        # HANDSFREE BRIEFING INTELLIGENCE

        briefing_response = self.briefing.handle(command)

        if briefing_response is not None:

            print("Bujji:", briefing_response)

            self.speak(briefing_response, "happy")

            return



        # HANDSFREE SCHEDULE INTELLIGENCE

        schedule_response = self.schedules.handle(command)

        if schedule_response is not None:

            print("Bujji:", schedule_response)

            self.speak(schedule_response, "calm")

            return



        # HANDSFREE REMINDER INTELLIGENCE

        reminder_response = self.reminders.handle(command)

        if reminder_response is not None:

            print("Bujji:", reminder_response)

            self.speak(reminder_response, "calm")

            return



        # PROACTIVE VOICE INTELLIGENCE

        proactive_response = self.proactive.handle(command)

        if proactive_response is not None:

            print("Bujji:", proactive_response)

            self.speak(proactive_response, "calm")

            return



        # HANDSFREE CAMERA INTELLIGENCE

        camera_response = self.camera_voice.handle(command)

        if camera_response is not None:

            print("Bujji:", camera_response)

            self.speak(
                camera_response,
                "calm"
            )

            return



        # HANDSFREE VISION INTELLIGENCE

        vision_response = self.vision.handle(command)

        if vision_response is not None:

            print("Bujji:", vision_response)

            self.speak(
                vision_response,
                "calm"
            )

            return



        # HANDSFREE GMAIL INTELLIGENCE

        gmail_response = self.gmail_voice.handle(command)

        if gmail_response is not None:

            print("Bujji:", gmail_response)

            self.speak(
                gmail_response,
                "calm"
            )

            return



        # HANDSFREE CALLING INTELLIGENCE

        calling_response = self.calling_voice.handle(
            command
        )

        if calling_response is not None:

            print("Bujji:", calling_response)

            self.speak(
                calling_response,
                "calm"
            )

            return



        # HANDSFREE WHATSAPP INTELLIGENCE

        whatsapp_response = self.whatsapp_voice.handle(
            command
        )

        if whatsapp_response is not None:

            print("Bujji:", whatsapp_response)

            self.speak(
                whatsapp_response,
                "calm"
            )

            return



        # HANDSFREE MUSIC INTELLIGENCE

        music_response = self.music.handle(command)

        if music_response is not None:

            print("Bujji:", music_response)

            self.speak(
                music_response,
                "happy"
            )

            return



        # OPERATION AWARENESS

        previous_result = self.operations.handle(command)

        if previous_result is not None:

            print("Bujji:", previous_result)

            self.speak(
                "Ram, I found your previous task result. "
                "You can check the screen.",
                "calm"
            )

            return



        if command.casefold().strip().rstrip(".!?") in {
            "clear conversation",
            "clear conversation context",
            "start a new conversation"
        }:

            self.context.clear()

            self.speak(
                "Okay Ram! Let's start a new conversation.",
                "happy"
            )

            return



        # PERSONAL MEMORY INTELLIGENCE

        memory_response = self.memory_ai.handle(command)

        if memory_response is not None:

            print("Bujji:", memory_response)

            if "[MEMORY RECALLED]" in memory_response:

                self.speak(
                    "Ram, I found your saved information.",
                    "happy"
                )

            else:

                self.speak(
                    "Ram, your memory request has been processed. "
                    "You can check the screen.",
                    "happy"
                )

            return



        # HANDSFREE DOCUMENT INTELLIGENCE

        previous_file = self.brain.generator.last_created

        document_response = self.documents.handle(command)

        current_file = self.brain.generator.last_created

        if document_response is not None:

            if (
                current_file
                and current_file is not previous_file
                and current_file.get("success")
            ):

                self.operations.record(
                    "Document creation",
                    "success",
                    document_response
                )

            elif re.search(
                r"failed|could not|couldn't|not be verified",
                document_response,
                flags=re.IGNORECASE
            ):

                self.operations.record(
                    "Document operation",
                    "failed",
                    document_response
                )


        if document_response is not None:

            print("Bujji:", document_response)

            self.speak(
                document_response,
                "calm"
            )

            return



        # UNIVERSAL COMMAND INTEGRATION

        from core.multi_action import MultiActionEngine
        from core.folder_discovery import FolderDiscovery

        command = re.sub(
            r"(?<=\d)\s*[xX]\s*(?=-?\d)",
            "*",
            command
        )

        multi = MultiActionEngine().parse(command)

        if multi is not None:

            if not multi.get("success"):

                self.speak(
                    "Ram, I couldn't understand that calculation.",
                    "gentle"
                )

                return

            records = self.brain.executor.execute([
                {
                    "tool": "open_application",
                    "arguments": {
                        "name": "calculator"
                    }
                }
            ])

            print(self.brain.verified_response(records))

            print(
                "[CALCULATION]",
                multi["expression"],
                "=",
                multi["answer"]
            )

            opened = (
                len(records) == 1
                and records[0]["result"].get("success")
            )

            prefix = (
                "I've requested Calculator to open. "
                if opened
                else "I couldn't open Calculator. "
            )

            self.speak(
                prefix + "The answer is " + multi["answer"],
                "happy"
            )

            return

        folder = re.fullmatch(
            r"open\s+(?:the\s+)?(.+?)\s+folder[.!?]*",
            command,
            flags=re.IGNORECASE
        )

        if folder:

            name = folder.group(1).strip()

            standard = {
                "downloads", "download", "documents",
                "desktop", "pictures", "videos", "music"
            }

            if name.casefold() not in standard:

                self.speak(
                    "Let me find that folder, Ram.",
                    "calm"
                )

                result = FolderDiscovery().open_folder(name)

                print("[FOLDER RESULT]", result)

                if result.get("success"):

                    self.speak(
                        "I've requested Windows to open "
                        "the folder.",
                        "happy"
                    )

                else:

                    self.speak(
                        "I couldn't uniquely locate that folder. "
                        "Please check the search results.",
                        "gentle"
                    )

                return



        # DIRECT LOCAL OPERATIONS

        from core.local_calculator import calculate
        from core.location_engine import open_location

        calculation = calculate(command)

        if calculation is not None:

            if calculation.get("success"):

                answer = calculation["answer"]

                self.operations.record(
                    "Local calculation",
                    "success",
                    calculation["expression"]
                    + " = " + answer
                )



                print(
                    "Bujji:",
                    calculation["expression"],
                    "=",
                    answer
                )

                self.speak(
                    "The answer is " + answer + ", Ram!",
                    "happy"
                )

            else:

                print(calculation.get("error"))

                self.speak(
                    "Sorry Ram, that calculation could not be completed.",
                    "gentle"
                )

            return

        location = open_location(command)

        if location is not None:

            if location.get("success"):

                print("[LOCATION]", location["path"])

                self.operations.record(
                    "Open folder or drive",
                    "requested",
                    "Windows received the request to open "
                    + location["name"]
                )



                self.speak(
                    "I've requested Windows to open "
                    + location["name"],
                    "happy"
                )

            else:

                print(location.get("error"))

                self.speak(
                    "Sorry Ram, I couldn't open that location.",
                    "gentle"
                )

            return



        routing = self.brain.router.classify(command)
        route = routing.get("route")

        print("[HANDSFREE ROUTE]", route)

        if route == "conversation":

            response = self.context.respond(command)

            print("Bujji:", response)

            if response:
                self.emotion.speak(command, response)

            return

        if route == "clarify":

            print("Bujji:", routing.get("reply", ""))

            self.speak(
                "Ram, could you clarify your request?",
                "gentle"
            )

            return

        if route in {"desktop", "system"}:

            plan = self.brain.create_plan(command)

            if plan.get("mode") == "conversation":

                response = plan.get("reply", "")

                if response and not plan.get("actions"):
                    print("Bujji:", response)
                    self.emotion.speak(command, response)

                return

            if not self.permissions.check_plan(command, plan):

                self.speak(
                    "Ram, that operation is not enabled "
                    "for automatic execution yet.",
                    "gentle"
                )

                return

            # Reject unrelated application launches.

            for action in plan.get("actions", []):

                if action.get("tool") in {
                    "open_application",
                    "launch_discovered_app"
                }:

                    args = action.get("arguments", {})

                    target = str(
                        args.get("name") or args.get("query") or ""
                    ).strip().casefold()

                    if not target or not re.search(
                        r"(?<!\w)" + re.escape(target) + r"(?!\w)",
                        command.casefold()
                    ):

                        print("[BLOCKED] Unrequested application:", target)

                        self.speak(
                            "Ram, I couldn't identify the "
                            "requested application reliably.",
                            "gentle"
                        )

                        return

            print("[HANDSFREE PLAN]", plan)

            records = self.brain.executor.execute(
                plan["actions"]
            )

            response = self.brain.verified_response(records)

            print("Bujji:", response)

            calculation = re.fullmatch(
                r"[-+*/.0-9\\s]+ = ([-+.,0-9]+)\\. "
                r"I verified the result in Calculator\\.",
                response.strip()
            )

            if calculation:

                self.speak(
                    "The answer is " + calculation.group(1),
                    "happy"
                )

                return

            completed = (
                len(records) == len(plan["actions"])
                and all(
                    item["result"].get("success")
                    for item in records
                )
            )

            if not completed:

                self.speak(
                    "Sorry Ram, I could not complete "
                    "all requested operations.",
                    "gentle"
                )

                return

            if len(records) == 1:

                tool = records[0]["tool"]

                if tool in {"get_datetime", "get_battery"}:

                    self.emotion.speak(command, response)

                    return

                if tool in {
                    "open_application",
                    "launch_discovered_app"
                }:

                    self.speak(
                        "I've requested Windows to open "
                        "your application.",
                        "happy"
                    )

                    return

                if tool in {
                    "internet_search",
                    "youtube_search",
                    "open_website"
                }:

                    self.speak(
                        "Ram, your browser result is ready. "
                        "You can check your screen.",
                        "happy"
                    )

                    return

            self.speak(
                "Ram, your result is ready on the screen.",
                "calm"
            )

            return

        if route == "research":

            self.speak(
                "Sure Ram! Let me research that for you.",
                "happy"
            )

            response = self.brain.respond(
                command,
                routing=routing
            )

            if response:

                self.speak(
                    "Your research result is available "
                    "on the screen.",
                    "calm"
                )

            return

        if route == "email":

            if self.permissions.email_read_allowed(command):

                response = self.brain.respond(
                    command,
                    routing=routing
                )

                if response:

                    self.speak(
                        "Ram, please check your private "
                        "email result on the screen.",
                        "calm"
                    )

                return

        self.speak(
            "Ram, this operation is not yet available "
            "in hands-free mode.",
            "gentle"
        )

    def start(self):

        print("=" * 50)
        print("          BUJJI HANDS-FREE AI")
        print("             Developed by Ram")
        print("=" * 50)

        print("Wake word: Hey Bujji")
        print("Sleep command: Go to sleep")
        print("Exit command: Shutdown Bujji")
        print("Online command recognition and speech enabled.")

        self.speak(
            "Hey Ram! I am online. "
            "Just call me whenever you need me.",
            "happy"
        )

        while self.running:

            try:

                if not self.active:

                    if not self.wake.wait_for_wake_word():
                        continue

                    self.active = True

                    self.speak(
                        "Yes Ram! I am listening.",
                        "happy"
                    )


                # SAFE PROACTIVE DELIVERY

                self.proactive.deliver()
                self.reminders.deliver(self.speak)
                self.schedules.deliver(self.speak)

                # BUJJI LATENCY PROFILER
                import time as latency_clock

                listen_started = latency_clock.perf_counter()

                result = self.listener.listen()

                print(
                    "[LISTEN + STT TIME]",
                    round(
                        latency_clock.perf_counter()
                        - listen_started, 3
                    ),
                    "seconds"
                )

                if not result.get("success"):

                    print("[LISTENER]", result.get("error"))

                    self.active = False

                    print("[BUJJI] Returning to standby.")

                    continue

                command = self.clean_command(
                    result["text"]
                )

                normalized = command.casefold().rstrip(".!?")

                print("\nRam:", command)

                if normalized in {
                    "go to sleep",
                    "sleep",
                    "stop listening",
                    "standby"
                }:

                    self.speak(
                        "Okay Ram! Call me whenever you need me.",
                        "caring"
                    )

                    self.active = False

                    continue

                if normalized in {
                    "shutdown bujji",
                    "exit bujji",
                    "close bujji",
                    "goodbye",
                    "bye",
                    "ok bye",
                    "okay bye",
                    "bye bujji",
                    "good night",
                    "see you later"
                }:

                    self.running = False

                    break

                if not command:
                    continue

                execute_started = latency_clock.perf_counter()

                self.execute(command)

                print(
                    "[EXECUTION + VOICE TIME]",
                    round(
                        latency_clock.perf_counter()
                        - execute_started, 3
                    ),
                    "seconds"
                )

            except KeyboardInterrupt:

                break

            except Exception as error:

                print("[BUJJI ERROR]", str(error))

                self.active = False

        self.speak(
            "Goodbye Ram! See you soon.",
            "caring"
        )


if __name__ == "__main__":

    HandsFreeBujji().start()
