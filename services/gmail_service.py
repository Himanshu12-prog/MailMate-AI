import base64
from email.message import EmailMessage
from typing import Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from config.settings import settings
from bs4 import BeautifulSoup


def is_gmail_connected() -> bool:
    """Checks whether a valid local OAuth token exists."""
    return settings.GOOGLE_TOKEN_FILE.exists()


def get_gmail_service(interactive: bool = False):
    """
    Authenticates via Google OAuth 2.0 and returns a Gmail API service object.
    If interactive=True and no valid token exists, opens the browser login flow.
    """
    creds: Optional[Credentials] = None

    if settings.GOOGLE_TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(settings.GOOGLE_TOKEN_FILE),
            settings.GMAIL_SCOPES,
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        elif interactive:
            if not settings.GOOGLE_CREDENTIALS_FILE.exists():
                raise FileNotFoundError(
                    "credentials.json not found in mailmate_ai/ folder. "
                    "Download it from Google Cloud Console first."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                str(settings.GOOGLE_CREDENTIALS_FILE),
                settings.GMAIL_SCOPES,
            )
            creds = flow.run_local_server(port=0)
        else:
            raise RuntimeError("Gmail is not connected yet. Connect it in Settings.")

        # Save token locally for future silent refreshes
        settings.GOOGLE_TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    return build("gmail", "v1", credentials=creds)


def create_gmail_draft(
    subject: str,
    body: str,
    to_email: Optional[str] = None,
    thread_id: Optional[str] = None,
    in_reply_to: Optional[str] = None,
    references: Optional[str] = None,
) -> dict:
    """
    Creates a Gmail DRAFT only.
    SAFETY: This app never calls messages().send() or drafts().send().
    """
    service = get_gmail_service(interactive=False)

    message = EmailMessage()
    message["Subject"] = subject.strip() if subject else "(No Subject)"
    if to_email and to_email.strip():
        message["To"] = to_email.strip()
    if in_reply_to:
        message["In-Reply-To"] = in_reply_to
    if references:
        message["References"] = references

    message.set_content(body)

    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    draft_body: dict = {"message": {"raw": encoded_message}}
    if thread_id:
        draft_body["message"]["threadId"] = thread_id

    return service.users().drafts().create(userId="me", body=draft_body).execute()


def disconnect_gmail() -> None:
    """Removes local token.json to disconnect the Gmail account."""
    if settings.GOOGLE_TOKEN_FILE.exists():
        settings.GOOGLE_TOKEN_FILE.unlink()


def _extract_body(payload: dict) -> str:
    """Recursively extracts clean plain text from a Gmail message payload."""
    mime_type = payload.get("mimeType", "")
    body_data = payload.get("body", {}).get("data")

    if mime_type == "text/plain" and body_data:
        return base64.urlsafe_b64decode(body_data).decode("utf-8", errors="replace").strip()

    if mime_type == "text/html" and body_data:
        html = base64.urlsafe_b64decode(body_data).decode("utf-8", errors="replace")
        return BeautifulSoup(html, "html.parser").get_text(separator="\n").strip()

    for part in payload.get("parts", []):
        text = _extract_body(part)
        if text:
            return text

    return ""


def list_recent_threads(max_results: int = 10) -> list[dict]:
    """Lists recent inbox email threads with Subject, From, and Snippet."""
    service = get_gmail_service(interactive=False)
    res = service.users().threads().list(
        userId="me",
        labelIds=["INBOX"],
        maxResults=max_results,
    ).execute()

    threads = []
    for item in res.get("threads", []):
        tid = item["id"]
        tdata = service.users().threads().get(
            userId="me",
            id=tid,
            format="metadata",
            metadataHeaders=["Subject", "From", "Date"],
        ).execute()
        msgs = tdata.get("messages", [])
        if not msgs:
            continue
        headers = {h["name"]: h["value"] for h in msgs[-1].get("payload", {}).get("headers", [])}
        threads.append(
            {
                "id": tid,
                "subject": headers.get("Subject", "(No Subject)"),
                "from": headers.get("From", "Unknown"),
                "date": headers.get("Date", ""),
                "snippet": item.get("snippet", ""),
            }
        )
    return threads


def get_thread_details(thread_id: str) -> dict:
    """Reads the full context and reply headers of a selected Gmail thread."""
    service = get_gmail_service(interactive=False)
    tdata = service.users().threads().get(userId="me", id=thread_id, format="full").execute()
    msgs = tdata.get("messages", [])
    if not msgs:
        raise ValueError("Selected thread has no messages.")

    last_msg = msgs[-1]
    headers = {h["name"]: h["value"] for h in last_msg.get("payload", {}).get("headers", [])}
    body_text = _extract_body(last_msg.get("payload", {}))

    return {
        "thread_id": thread_id,
        "subject": headers.get("Subject", "(No Subject)"),
        "from": headers.get("From", ""),
        "date": headers.get("Date", ""),
        "message_id": headers.get("Message-ID", headers.get("Message-Id", "")),
        "references": headers.get("References", ""),
        "body": body_text[:3000],  # Keep context clean for the LLM
    }


