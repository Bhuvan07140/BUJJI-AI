import re
import unicodedata


class MusicNormalizer:

    def __init__(self):

        self.aliases = {
            "chutkule": "chuttamalle",
            "chhota malle": "chuttamalle",
            "chutta malle": "chuttamalle",
            "o mara manishi": "o maramanishi",
            "oo mara manishi": "o maramanishi",
            "devra": "devara"
        }

        print("[MUSIC NORMALIZER] Ready.")

    def normalize(self, query):

        text = unicodedata.normalize(
            "NFKC", query
        ).casefold()

        text = re.sub(r"[^\w\s]", " ", text)
        text = " ".join(text.split())

        for alias, corrected in self.aliases.items():

            text = re.sub(
                rf"\b{re.escape(alias)}\b",
                corrected,
                text
            )

        return text

    def matching_key(self, text):

        text = self.normalize(text)

        text = re.sub(
            r"\b(song|songs|video|official|full|"
            r"lyrical|lyrics|4k|hd)\b",
            "",
            text
        )

        return "".join(text.split())
