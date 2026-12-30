import re
from difflib import SequenceMatcher

from core.music_normalizer import MusicNormalizer


class MusicMatcher:

    def __init__(self):

        self.normalizer = MusicNormalizer()

        print("[MUSIC MATCHER] Ready.")

    def clean_query(self, query):

        parts = re.split(
            r"\bplay\s+",
            query,
            flags=re.IGNORECASE
        )

        parts = [
            part.strip()
            for part in parts
            if part.strip()
        ]

        if parts:
            query = parts[-1]

        return self.normalizer.normalize(query)

    def score(self, query, title):

        query = self.clean_query(query)

        target = self.normalizer.matching_key(query)
        candidate = self.normalizer.matching_key(title)

        if not target or not candidate:
            return 0.0

        if target == candidate:
            return 1.0

        if len(target) >= 6 and target in candidate:
            return 0.98

        return min(
            0.79,
            SequenceMatcher(
                None, target, candidate
            ).ratio()
        )

    def select(self, query, videos):

        ranked = []

        for video in videos:

            score = self.score(
                query,
                video.get("title", "")
            )

            ranked.append({
                **video,
                "score": round(score, 3)
            })

        ranked.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        for video in ranked[:5]:

            print(
                "[MUSIC SCORE]",
                video["score"],
                video["title"]
            )

        if not ranked or ranked[0]["score"] < 0.90:

            return {
                "success": False,
                "error": "No reliable song match.",
                "candidates": ranked[:3]
            }

        return {
            "success": True,
            "video": ranked[0]
        }
