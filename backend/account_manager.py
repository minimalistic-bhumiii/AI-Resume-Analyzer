"""Recruiter accounts stored in DATA/recruiter_accounts.json with hashed passwords."""

import hashlib
import hmac
import json
import os
import re
from pathlib import Path

# Resolved from this file, so it works no matter where the app is launched from.
ACCOUNTS_FILE = Path(__file__).resolve().parent.parent / "DATA" / "recruiter_accounts.json"

_ITERATIONS = 200_000
_MIN_PASSWORD_LENGTH = 6
_EMAIL_SHAPE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def _hash_password(password, salt_hex):
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), _ITERATIONS
    )
    return digest.hex()


def _load_accounts():
    try:
        with open(ACCOUNTS_FILE, "r", encoding="utf-8") as file:
            accounts = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    return accounts if isinstance(accounts, list) else []


def _save_accounts(accounts):
    ACCOUNTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    temp_file = ACCOUNTS_FILE.with_suffix(".tmp")
    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(accounts, file, indent=4)
    os.replace(temp_file, ACCOUNTS_FILE)  # never leaves a half-written file


def _make_password_fields(password):
    salt = os.urandom(16).hex()
    return {"salt": salt, "password_hash": _hash_password(password, salt)}


def authenticate_recruiter(company_email, password):
    """Return (True, company_name) for a correct email and password."""
    email = (company_email or "").strip().lower()
    password = password or ""
    accounts = _load_accounts()

    for account in accounts:
        if str(account.get("company_email", "")).strip().lower() != email:
            continue

        if "password_hash" in account:
            expected = account["password_hash"]
            actual = _hash_password(password, account.get("salt", ""))
            ok = hmac.compare_digest(actual, expected)
        else:
            # Older accounts stored the password as plain text: accept it once,
            # then replace it with a hash.
            stored = str(account.get("password", ""))
            ok = hmac.compare_digest(stored.encode("utf-8"), password.encode("utf-8"))
            if ok:
                account.pop("password", None)
                account.update(_make_password_fields(password))
                _save_accounts(accounts)

        if ok:
            return True, account.get("company_name", "")
        return False, ""

    return False, ""


def register_recruiter(company_name, company_email, password):
    """Create an account. Returns (success, message)."""
    company_name = (company_name or "").strip()
    company_email = (company_email or "").strip()
    password = password or ""

    if not company_name:
        return False, "Please enter the company name."
    if not _EMAIL_SHAPE.fullmatch(company_email):
        return False, "Please enter a valid company email address."
    if len(password) < _MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {_MIN_PASSWORD_LENGTH} characters long."

    accounts = _load_accounts()
    if any(str(acc.get("company_email", "")).strip().lower() == company_email.lower()
           for acc in accounts):
        return False, "An account with this company email already exists."

    accounts.append({
        "company_name": company_name,
        "company_email": company_email,
        **_make_password_fields(password),
    })
    _save_accounts(accounts)
    return True, "Account created successfully."