import json

from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


ROOT = Path(__file__).resolve().parents[1]

CREDENTIALS_FILE = (
    ROOT / "credentials" / "gmail_credentials.json"
)

TOKEN_FILE = (
    ROOT / "credentials" / "gmail_token.json"
)

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send"
]


class GmailEngine:

    def __init__(self):
        self.service = None

    def authenticate(self):

        if not CREDENTIALS_FILE.is_file():
            raise FileNotFoundError(
                "Gmail credentials file is missing."
            )

        config = json.loads(
            CREDENTIALS_FILE.read_text(
                encoding="utf-8-sig"
            )
        )

        if "installed" not in config:
            raise ValueError(
                "Desktop OAuth credentials required."
            )

        credentials = None

        if TOKEN_FILE.exists():

            credentials = (
                Credentials.from_authorized_user_file(
                    str(TOKEN_FILE),
                    SCOPES
                )
            )

        if not credentials or not credentials.valid:

            if (
                credentials
                and credentials.expired
                and credentials.refresh_token
            ):

                credentials.refresh(Request())

            else:

                print(
                    "[GMAIL] Google authorization required."
                )

                flow = (
                    InstalledAppFlow.from_client_config(
                        config,
                        SCOPES
                    )
                )

                credentials = flow.run_local_server(
                    port=0
                )

            TOKEN_FILE.write_text(
                credentials.to_json(),
                encoding="utf-8"
            )

        self.service = build(
            "gmail",
            "v1",
            credentials=credentials,
            cache_discovery=False
        )

        print("[GMAIL] Authentication successful.")

        return self.service

    def get_profile(self):

        try:

            if self.service is None:
                self.authenticate()

            profile = (
                self.service.users()
                .getProfile(userId="me")
                .execute()
            )

            return {
                "success": True,
                "email": profile.get("emailAddress"),
                "messages_total": profile.get(
                    "messagesTotal"
                ),
                "threads_total": profile.get(
                    "threadsTotal"
                )
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }


if __name__ == "__main__":

    gmail = GmailEngine()

    print("\n=== BUJJI GMAIL AUTHENTICATION ===")

    result = gmail.get_profile()

    print(json.dumps(result, indent=2))
