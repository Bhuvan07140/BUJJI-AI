import re
import time
from difflib import SequenceMatcher
from urllib.parse import urlparse, parse_qs

from tools.browser_tools import (
    _browser_engine,
    youtube_search
)


class MusicEngine:

    def __init__(self):

        self.current_title = None
        self.current_url = None

    def normalize(self, text):

        return re.sub(
            r"[^a-z0-9]+",
            " ",
            text.casefold()
        ).strip()

    def score(self, query, title):

        ignored = {
            "song", "songs", "music", "video",
            "official", "play", "the", "lyrical"
        }

        query_words = [
            word for word in self.normalize(query).split()
            if word not in ignored
        ]

        title_words = self.normalize(title).split()

        if not query_words or not title_words:
            return 0

        scores = []

        for word in query_words:

            similarity = max(
                SequenceMatcher(None, word, candidate).ratio()
                for candidate in title_words
            )

            scores.append(similarity)

        return sum(scores) / len(scores)

    def play(self, query):

        try:

            print("[MUSIC SEARCH]", query)

            result = youtube_search(query)

            if not result.get("success"):
                return result

            page = _browser_engine.page

            links = page.locator(
                "ytd-video-renderer a#video-title"
            )

            links.first.wait_for(
                state="visible",
                timeout=15000
            )

            candidates = links.evaluate_all("""
                elements => elements.slice(0, 15).map(a => ({
                    title: (a.getAttribute("title")
                        || a.innerText || "").trim(),
                    url: a.href
                }))
            """)

            matches = []

            for item in candidates:

                title = item.get("title", "")
                url = item.get("url", "")

                parsed = urlparse(url)

                if parsed.scheme != "https":
                    continue

                if parsed.hostname not in {
                    "www.youtube.com",
                    "youtube.com"
                }:
                    continue

                if parsed.path != "/watch":
                    continue

                video_id = parse_qs(
                    parsed.query
                ).get("v", [""])[0]

                if not re.fullmatch(
                    r"[A-Za-z0-9_-]{11}",
                    video_id
                ):
                    continue

                score = self.score(query, title)

                print(
                    "[MUSIC MATCH]",
                    round(score, 2),
                    title
                )

                if score >= 0.80:

                    matches.append({
                        "title": title,
                        "url": url,
                        "score": score
                    })

            if not matches:

                return {
                    "success": False,
                    "error": "No sufficiently matching video found."
                }

            matches.sort(
                key=lambda item: item["score"],
                reverse=True
            )

            selected = matches[0]

            print("[SELECTED SONG]", selected["title"])

            result = _browser_engine.navigate(
                selected["url"]
            )

            if not result.get("success"):
                return result

            page = _browser_engine.page

            video = page.locator("video").first

            video.wait_for(
                state="visible",
                timeout=20000
            )

            self.current_title = selected["title"]
            self.current_url = selected["url"]

            player = page.locator("#movie_player")

            if player.locator(".ad-showing").count() or (
                player.count()
                and "ad-showing" in (
                    player.get_attribute("class") or ""
                )
            ):

                return {
                    "success": True,
                    "playing": False,
                    "title": self.current_title,
                    "warning": "Advertisement currently playing."
                }

            if video.evaluate("(v) => v.paused"):

                button = page.locator(
                    ".ytp-play-button"
                ).first

                button.click(timeout=5000)

            page.wait_for_timeout(1500)

            before = video.evaluate("(v) => v.currentTime")

            page.wait_for_timeout(1500)

            state = video.evaluate("""
                v => ({
                    paused: v.paused,
                    ended: v.ended,
                    time: v.currentTime
                })
            """)

            ad_active = (
                "ad-showing" in (
                    player.get_attribute("class") or ""
                )
                if player.count() else False
            )

            playing = (
                not ad_active
                and not state["paused"]
                and not state["ended"]
                and state["time"] > before
            )

            return {
                "success": True,
                "playing": playing,
                "title": self.current_title,
                "url": self.current_url
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def control(self, action):

        try:

            page = _browser_engine.page

            if not page or page.is_closed():

                return {
                    "success": False,
                    "error": "No active music player."
                }

            if not self.current_url:

                return {
                    "success": False,
                    "error": "No selected music video."
                }

            current = urlparse(page.url)
            selected = urlparse(self.current_url)

            if (
                current.hostname != selected.hostname
                or current.path != "/watch"
                or parse_qs(current.query).get("v")
                != parse_qs(selected.query).get("v")
            ):

                return {
                    "success": False,
                    "error": "The selected music page is no longer active."
                }

            video = page.locator("video").first

            if action == "pause":

                video.evaluate("(v) => v.pause()")

            elif action == "resume":

                if video.evaluate("(v) => v.paused"):

                    page.locator(
                        ".ytp-play-button"
                    ).first.click(timeout=5000)

            elif action == "stop":

                video.evaluate("""
                    v => {
                        v.pause();
                        v.currentTime = 0;
                    }
                """)

            elif action == "mute":

                video.evaluate("(v) => v.muted = true")

            elif action == "unmute":

                video.evaluate("(v) => v.muted = false")

            elif action != "status":

                return {
                    "success": False,
                    "error": "Unknown music command."
                }

            state = video.evaluate("""
                v => ({
                    paused: v.paused,
                    muted: v.muted,
                    time: v.currentTime,
                    volume: v.volume
                })
            """)

            verified = {
                "pause": state["paused"],
                "resume": not state["paused"],
                "stop": state["paused"] and state["time"] < 1,
                "mute": state["muted"],
                "unmute": not state["muted"],
                "status": True
            }[action]

            return {
                "success": verified,
                "action": action,
                "title": self.current_title,
                "state": state
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
