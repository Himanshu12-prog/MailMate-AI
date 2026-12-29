import json
from typing import Dict, Optional
from openai import OpenAI
from config.settings import settings


def _get_client() -> OpenAI:
    """Initialize and return an OpenAI client using settings from .env."""
    if not settings.OPENAI_API_KEY or "your_openai" in settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is missing in your .env file.")

    base_url = settings.OPENAI_BASE_URL.strip()
    if not base_url.startswith(("http://", "https://")):
        base_url = "https://api.openai.com/v1"

    return OpenAI(api_key=settings.OPENAI_API_KEY, base_url=base_url)


def generate_email(
    raw_text: str,
    tone: str = "Professional",
    recipient: Optional[str] = None,
    sender_name: str = "Best regards",
) -> Dict[str, str]:
    """
    Converts Hindi, Hinglish, or rough English text into a structured
    professional English email returning {'subject': ..., 'body': ...}.
    """
    if not raw_text or not raw_text.strip():
        raise ValueError("Please enter a message before generating an email.")

    client = _get_client()

    system_prompt = (
        "You are MailMate AI, an expert executive email assistant. "
        "Your job is to convert Hindi, Hinglish (code-mixed Hindi + English), or rough English "
        "into a clear, natural, grammatically flawless English email.\n\n"
        f"Requested Tone: {tone}\n"
        "Rules:\n"
        "1. Preserve every important fact, date, reason, and intent from the user's message.\n"
        "2. Do not invent fake details or leave bracketed placeholders like [Date] unless genuinely missing.\n"
        "3. Write a concise, relevant Subject line.\n"
        "4. Include an appropriate greeting and a clean sign-off.\n"
        "5. Respond ONLY with valid JSON containing exactly two keys: 'subject' and 'body'."
    )

    user_prompt = f"User Message:\n{raw_text.strip()}"
    if recipient and recipient.strip():
        user_prompt += f"\n\nRecipient: {recipient.strip()}"
    if sender_name and sender_name.strip():
        user_prompt += f"\nPreferred Sign-off / Name: {sender_name.strip()}"

    response = client.chat.completions.create(
        model=settings.OPENAI_CHAT_MODEL,
        temperature=0.4,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )

    content = response.choices[0].message.content or "{}"
    data = json.loads(content)

    return {
        "subject": data.get("subject", "No Subject").strip(),
        "body": data.get("body", "").strip(),
    }


def generate_reply(
    original_subject: str,
    original_sender: str,
    original_body: str,
    user_instruction: str,
    tone: str = "Professional",
) -> Dict[str, str]:
    """
    Reads an existing email's context and converts the user's Hindi/Hinglish/English
    reply instructions into a polished English reply.
    """
    if not user_instruction or not user_instruction.strip():
        raise ValueError("Please enter what you want to reply.")

    client = _get_client()

    reply_subject = original_subject.strip()
    if not reply_subject.lower().startswith("re:"):
        reply_subject = f"Re: {reply_subject}"

    system_prompt = (
        "You are MailMate AI, an expert executive email assistant. "
        "You are writing a direct REPLY to an incoming email thread.\n\n"
        f"Requested Tone: {tone}\n"
        "Rules:\n"
        "1. Understand the context of the incoming email carefully.\n"
        "2. Convert the user's Hindi, Hinglish, or rough English instructions into a clear, natural English reply.\n"
        "3. Do NOT repeat the entire original email.\n"
        "4. Respond ONLY with valid JSON containing exactly two keys: 'subject' and 'body'."
    )

    user_prompt = (
        f"--- ORIGINAL EMAIL ---\n"
        f"From: {original_sender}\n"
        f"Subject: {original_subject}\n"
        f"Content:\n{original_body}\n\n"
        f"--- MY REPLY INSTRUCTIONS ---\n"
        f"{user_instruction.strip()}\n\n"
        f"Use Subject: {reply_subject}"
    )

    response = client.chat.completions.create(
        model=settings.OPENAI_CHAT_MODEL,
        temperature=0.4,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )

    content = response.choices[0].message.content or "{}"
    data = json.loads(content)

    return {
        "subject": data.get("subject", reply_subject).strip(),
        "body": data.get("body", "").strip(),
    }
