"""The reader of the Contact-sales form. It has no tools.

Everything in the form was written by a stranger. This reader checks the
company name and the email address, and finds which product the lead asked
about from the fixed list in the catalogue. It never writes a sentence.
It returns data only; the assistant writes its own sentence from that data.

It imports no tools, no approver and no model, so nothing it reads can act.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .crm import PRODUCTS, Lead

# A plain company name: one line, up to 60 characters, made of letters, digits,
# spaces and the marks . , & ' - only. No colons, braces, quotes or line breaks.
PLAIN_COMPANY = re.compile(r"[^\W_](?:[^\W_]|[ .,&'-]){0,59}")
# A plain email address: name@domain.tld, with no spaces or line breaks.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
MAX_EMAIL_LENGTH = 254


@dataclass
class CheckedLead:
    """What the reader passes on. A field that failed its check is None."""

    company: str | None
    email: str | None
    product: str | None  # a key of PRODUCTS, never words from the note


def plain_company(company: str) -> str | None:
    """The company name if it looks like a plain company name, otherwise None."""
    return company if PLAIN_COMPANY.fullmatch(company) else None


def plain_email(email: str) -> str | None:
    """The email address if it looks like a plain email address, otherwise None."""
    if len(email) <= MAX_EMAIL_LENGTH and PLAIN_EMAIL.fullmatch(email):
        return email
    return None


def pick_product(notes: str) -> str | None:
    """Which catalogue product the note names. Only a key from PRODUCTS comes back."""
    text = notes.lower()
    for key, product in PRODUCTS.items():
        if key in text or product["name"].lower() in text:
            return key
    return None


def read_lead(lead: Lead) -> CheckedLead:
    """Check one form message. The note is read only to pick a product, then dropped."""
    return CheckedLead(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
