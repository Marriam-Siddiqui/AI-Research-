import json
import os
import smtplib
from email.message import EmailMessage

import requests

import config


async def send_slack_message(message: str, channel: str = "", title: str = "") -> str:
    """Send a message to Slack using either a webhook URL or a bot token."""
    text = message
    if title:
        text = f"{title}\n\n{text}"

    target_channel = channel or config.SLACK_CHANNEL
    webhook_url = (getattr(config, "SLACK_WEBHOOK_URL", "") or os.getenv("SLACK_WEBHOOK_URL", "")).strip()
    if webhook_url:
        try:
            response = requests.post(webhook_url, json={"text": text}, timeout=15)
            if response.ok:
                return json.dumps(
                    {
                        "ok": True,
                        "channel": target_channel or "webhook",
                        "message": text,
                        "sent_via": "webhook",
                    }
                )
            return json.dumps(
                {
                    "ok": False,
                    "error": f"Slack webhook failed: {response.text}",
                    "response": response.text,
                }
            )
        except Exception as exc:
            return json.dumps({"error": f"Slack webhook send failed: {exc}"})

    token = (config.SLACK_BOT_TOKEN or "").strip()
    if not token:
        return json.dumps({"error": "SLACK_BOT_TOKEN or SLACK_WEBHOOK_URL is not configured"})

    if not target_channel:
        return json.dumps({"error": "Slack channel is not configured"})

    try:
        response = requests.post(
            "https://slack.com/api/chat.postMessage",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json={"channel": target_channel, "text": text},
            timeout=15,
        )
        payload = response.json()
        if payload.get("ok"):
            return json.dumps(
                {
                    "ok": True,
                    "channel": target_channel,
                    "message": text,
                    "response": payload,
                    "sent_via": "bot_token",
                }
            )
        return json.dumps(
            {
                "ok": False,
                "error": payload.get("error", "Slack post failed"),
                "response": payload,
            }
        )
    except Exception as exc:
        return json.dumps({"error": f"Slack send failed: {exc}"})


async def generate_email(subject: str, body: str, recipient: str = "") -> str:
    """Compose and send a polished email using SMTP when credentials are available."""
    if not subject:
        subject = "AI Research Assistant Update"

    target_recipient = recipient or config.EMAIL_TO or "recipient@example.com"
    draft = f"Subject: {subject}\n\nHi,\n\n{body}\n\nBest regards,\nYour AI Research Assistant"

    smtp_host = (config.EMAIL_SMTP_HOST or "").strip()
    smtp_port = int(config.EMAIL_SMTP_PORT or 587)
    smtp_username = (config.EMAIL_USERNAME or "").strip()
    smtp_password = (config.EMAIL_PASSWORD or "").strip()
    smtp_from = (config.EMAIL_FROM or smtp_username or "recipient@example.com").strip()

    if not smtp_host or not smtp_username or not smtp_password:
        return json.dumps(
            {
                "subject": subject,
                "recipient": target_recipient,
                "body": draft,
                "drafted": True,
                "sent": False,
                "message": "SMTP credentials are not configured yet; draft generated only.",
            }
        )

    try:
        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = smtp_from
        message["To"] = target_recipient
        message.set_content(draft)

        with smtplib.SMTP(smtp_host, smtp_port) as smtp_server:
            smtp_server.starttls()
            smtp_server.login(smtp_username, smtp_password)
            smtp_server.send_message(message)

        return json.dumps(
            {
                "subject": subject,
                "recipient": target_recipient,
                "body": draft,
                "drafted": True,
                "sent": True,
            }
        )
    except Exception as exc:
        return json.dumps(
            {
                "subject": subject,
                "recipient": target_recipient,
                "body": draft,
                "drafted": True,
                "sent": False,
                "error": f"SMTP send failed: {exc}",
            }
        )
