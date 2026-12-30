import re


class SentenceBuffer:

    def __init__(self):

        self.buffer = ""

    def add(self, token):

        self.buffer += token

        sentences = []

        while True:

            match = re.search(
                r"[.!?](?=\s)",
                self.buffer
            )

            if match is None:
                break

            end = match.end()

            sentence = self.buffer[:end].strip()

            self.buffer = self.buffer[end:].lstrip()

            if sentence:
                sentences.append(sentence)

        return sentences

    def flush(self):

        remaining = self.buffer.strip()

        self.buffer = ""

        return remaining
