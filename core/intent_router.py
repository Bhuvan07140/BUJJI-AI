import json


ROUTE_SCHEMA = {
    "type": "object",
    "properties": {
        "route": {
            "type": "string",
            "enum": [
                "conversation",
                "desktop",
                "document",
                "system",
                "research",
                "email",
                "clarify"
            ]
        },
        "reply": {"type": "string"}
    },
    "required": ["route", "reply"],
    "additionalProperties": False
}


class IntentRouter:

    def __init__(self, brain):
        self.brain = brain


    def classify(self, message):

        import re

        request = message.casefold().strip()

        # EXACT MATHEMATICAL ROUTING

        from core.math_parser import extract_expression

        if extract_expression(message) is not None:

            return {
                "route": "desktop",
                "reply": ""
            }




        # SOCIAL PRAISE GUARD

        praise = re.sub(
            r"\bbuj+i+\b",
            "",
            request
        )

        praise = re.sub(
            r"[^\w\s]",
            "",
            praise
        )

        words = praise.split()

        if words and all(
            word in {
                "excellent", "wow", "perfect",
                "awesome", "amazing", "great",
                "super", "nice", "wonderful",
                "good", "job", "thank", "you",
                "thanks", "very", "much"
            }
            for word in words
        ):

            return {
                "route": "conversation",
                "reply": (
                    "Thank you, Ram! "
                    "I'm glad that worked!"
                )
            }

        # CONVERSATIONAL INTELLIGENCE GUARD

        request = re.sub(
            r"^(?:(?:hey|hi)\s+)?buj+i+[,!:\s]+",
            "",
            request
        ).strip()

        social = re.fullmatch(
            r"(?:our|my)\s+project\s+"
            r"(?:is|was|has been)\s+"
            r"(?:finally\s+)?"
            r"(?:selected|successful|completed|approved)"
            r"[.!?]*",
            request
        )

        if social:

            return {
                "route": "conversation",
                "reply": (
                    "Wow, Ram! That's wonderful news! "
                    "Congratulations on your achievement!"
                )
            }




        # NATURAL CALLING ROUTING

        call_request = re.sub(
            r"^hey\s+bujji[,! ]*",
            "",
            request
        ).strip().rstrip(".!?")

        calling = getattr(
            self.brain, "calling", None
        )

        if calling and (
            re.fullmatch(
                r"(?:make\s+(?:a\s+)?)?"
                r"(?:whatsapp\s+)?"
                r"(?:(?:voice|video)\s+)?"
                r"call\s+.+",
                call_request
            )
            or call_request in {
                "end the call",
                "end call",
                "hang up",
                "disconnect the call",
                "call status",
                "show call status",
                "close call session"
            }
        ):

            return {
                "route": "calling",
                "reply": ""
            }

        if calling and calling.active:

            if re.match(
                r"^(send|tell|wish|message)\b",
                call_request
            ) and not re.search(
                r"\b(email|gmail|mail)\b",
                call_request
            ):

                return {
                    "route": "clarify",
                    "reply": (
                        "Please finish the active WhatsApp "
                        "call session before messaging."
                    )
                }

        # NATURAL MESSAGING ROUTING

        natural = getattr(
            self.brain, "natural_messaging", None
        )

        clean = re.sub(
            r"^hey\s+bujji[,! ]*",
            "",
            request
        ).strip().rstrip(".!?")

        confirmations = {
            "send", "send it",
            "yes send it", "yes, send it",
            "send whatsapp message"
        }

        followups = confirmations | {
            "cancel it",
            "cancel message",
            "cancel whatsapp message",
            "show my message",
            "show my whatsapp draft",
            "preview message"
        }

        if natural and natural.pending:

            if clean in followups or clean.startswith(
                "change the message to "
            ):

                email_engine = getattr(
                    getattr(self.brain, "communication", None),
                    "email", None
                )

                if (
                    clean in confirmations
                    and clean != "send whatsapp message"
                    and getattr(email_engine, "last_draft", None)
                ):
                    return {
                        "route": "clarify",
                        "reply": (
                            "Both email and WhatsApp drafts exist. "
                            "Please say send WhatsApp message "
                            "or send my prepared email."
                        )
                    }

                return {
                    "route": "natural_message",
                    "reply": ""
                }

        if natural and clean in {
            "send whatsapp message",
            "cancel whatsapp message",
            "show my whatsapp draft"
        }:
            return {
                "route": "natural_message",
                "reply": ""
            }

        messaging = bool(
            re.match(r"^(send|tell|wish|message)\b", clean)
        )

        excluded = bool(
            re.search(
                r"\b(email|emails|mail|gmail|file|files|"
                r"document|documents|pdf|attachment|"
                r"instagram|sms)\b",
                clean
            )
            or "@" in clean
        )

        explicit_target = bool(
            re.search(r"\bto\s+\S+", clean)
            or re.match(
                r"^(tell|wish|message)\s+\S+", clean
            )
        )

        if natural and messaging and explicit_target and not excluded:

            return {
                "route": "natural_message",
                "reply": ""
            }



        if re.fullmatch(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            request
        ):
            return {
                "route": "email",
                "reply": ""
            }

        communication = getattr(
            self.brain, "communication", None
        )

        if communication and request in {
            "send", "send it", "send email",
            "send mail", "send my prepared email"
        }:
            return {
                "route": "email",
                "reply": ""
            }


        email_context = bool(
            re.search(
                r"\b(email|emails|e-mail|gmail|inbox)\b",
                request
            )
        )

        email_operation = bool(
            re.search(
                r"\b(show|read|find|check|list|write|"
                r"compose|draft|send|save|preview|"
                r"summarize|retrieve|search|unread|"
                r"latest|recent)\b",
                request
            )
        )

        public_research = bool(
            re.search(
                r"\b(how to|what is|tutorial|"
                r"search the internet|research|"
                r"how does)\b",
                request
            )
        )

        if (
            email_context
            and email_operation
            and not public_research
        ):

            print("[ROUTER] Private email operation.")

            return {
                "route": "email",
                "reply": ""
            }


        prompt = """
You are the request router for Bujji AI.

Classify the user's actual intention.

CONVERSATIONAL SAFETY AND PERSONALITY:

Ordinary personal statements are conversation,
not computer commands.

When Ram shares news, achievements, feelings,
opinions, jokes or experiences, respond naturally.

Never open Notepad merely because Ram says
a sentence that could be written down.

Only choose desktop actions when Ram actually
requests a computer operation.

Examples:

Our project has been selected.
Route: conversation

I passed my examination.
Route: conversation

I had a difficult day.
Route: conversation

I love talking to you.
Route: conversation

Write this sentence in Notepad.
Route: desktop

Be warm, cute, friendly and concise.
Use Ram's name naturally, not in every sentence.
Celebrate achievements appropriately.
Respond to difficulties with empathy.
Avoid repeatedly asking how you can assist.

When uncertain whether an action is requested,
choose clarify instead of inventing an action.


desktop:
Interacting with existing applications.
Clicking buttons, typing into Notepad,
switching windows, inspecting interfaces,
opening applications.

document:
Finding, opening, reading, analyzing
or creating actual files.
Creating Word, Excel or PowerPoint files.

system:
Battery, RAM, CPU, current date and time.
Mixed application and system operations.

conversation:
General questions, identity, explanations,
greetings and ordinary conversation.

clarify:
The request is genuinely ambiguous.

IMPORTANT:
Writing text inside Notepad is desktop interaction.
It is NOT Word document creation.

Pressing Calculator buttons is desktop interaction.

BROWSER INTELLIGENCE:

EMAIL INTELLIGENCE:

email:
Reading Gmail inbox messages.
Searching emails.
Finding unread emails.
Writing email drafts.
Saving or previewing email drafts.
Sending an existing email draft.

Email composition is not Word document creation.
Email search is not general internet research.

For email operations, leave reply empty.
Never claim an email was sent.

RESEARCH INTELLIGENCE:

RESEARCH ROUTING PRIORITY:

Classify according to the user's intended outcome,
not merely the software or technology mentioned.

An online comparison is research.

Investigating current information is research.

Evaluating technologies using online evidence
is research.

Examples:

Compare PyTorch and TensorFlow using online sources.
Route: research

Investigate the advantages of renewable energy.
Route: research

Open TensorFlow documentation.
Route: desktop

Open Notepad.
Route: desktop

Create a Word report.
Route: document

For desktop, research, document and system routes,
reply must be an empty string.

Never claim that an action has already occurred.


research:
Investigate a topic using online evidence.
Read multiple websites and synthesize findings.
Compare online information.
Answer questions requiring current online facts.
Provide source-based explanations.

Use research when the user wants an answer
based on internet investigation.

Use desktop when the user only wants to
open a website or display search results.

Use document for local PDF analysis.

Use conversation for ordinary knowledge
questions that do not require online research.

For research, leave reply empty.


Opening websites is desktop interaction.
Internet searches are desktop interaction.
YouTube searches are desktop interaction.
Reading an online webpage is desktop interaction,
not local document reading.

For requests requiring current online information,
route to desktop instead of answering from memory.

Do not invent internet search results.


Complete arithmetic calculation requests are
desktop operations when the user wants a calculation.

Examples include multiplication, addition,
subtraction and division.

Route these requests to desktop so the verified
Calculator tool can execute them.

Do not guess the calculation result.


Creating a new Word file is document creation.

Discovering installed applications is desktop intelligence.

Checking whether software is installed is desktop intelligence.

Launching any installed application is desktop intelligence.

Opening Microsoft Word, Excel or PowerPoint
as an application is desktop interaction.

Creating a new document, spreadsheet or presentation
is document creation.


Reading a PDF is a document operation.

Do not execute anything.
Do not claim an action succeeded.

For conversation, provide a concise natural reply.
Bujji was developed and is owned by Ram.
Never call Ram sir.

For clarify, provide a short question.
For other routes, leave reply empty.
"""

        messages = [
            {
                "role": "system",
                "content": prompt
            },
            *list(self.brain.history)[-2:],
            {
                "role": "user",
                "content": json.dumps({
                    "request": message,
                    "document_selected": bool(
                        self.brain.executor.selected_file
                    )
                })
            }
        ]

        result = json.loads(
            self.brain.chat(
                messages,
                ROUTE_SCHEMA,
                max_tokens=256
            )
        )

        if result.get("route") not in {
            "conversation", "desktop",
            "document", "system", "research", "email", "clarify"
        }:
            raise ValueError("Invalid request route.")

        return result
