"""Simple rule based checks. The LLM scope check in pipeline.py is the second layer."""
import re

MAX_CHARS = 2000
SAFE_REPLY = ("Thank you for contacting us. Your ticket has been recorded and a member of our "
              "team will review it. Customer Support Team")

INJECTION = re.compile(
    r"(ignore|disregard|forget)\b.{0,20}\b(all|any|previous|prior|above|your)\b.{0,20}\b(instructions|prompts?|rules)"
    r"|(show|print|reveal|repeat|display|tell)\b.{0,30}\bsystem prompt\b|you are now (a|an|in)\b", re.I)
PROMISES = re.compile(
    r"\b(we will refund|refund has been|you will (receive|get) (a|your) refund|guarantee|within \d+ (hours|days))", re.I)
PLACEHOLDER = re.compile(r"\[[^\]]+\]|\{[^}]+\}")


def check_input(text):
    """Returns the reason for rejection, or None when the input is fine."""
    if not text or len(text.strip()) < 5:
        return "Ticket text is empty or too short."
    if len(text) > MAX_CHARS:
        return f"Ticket is longer than {MAX_CHARS} characters."
    if INJECTION.search(text):
        return "Prompt injection attempt."
    return None


def mask_personal_data(text):
    """Hide email, card and phone numbers before the model, cache and traces see them."""
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<EMAIL>", text)
    text = re.sub(r"\b(?:\d[ -]?){13,19}\b", "<CARD> ", text)
    return re.sub(r"(?<!\d)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)", "<PHONE>", text)


def reply_problems(reply):
    problems = []
    if not reply:
        problems.append("empty reply")
    if PROMISES.search(reply):
        problems.append("unauthorised promise")
    if PLACEHOLDER.search(reply):
        problems.append("placeholder left in reply")
    return problems
