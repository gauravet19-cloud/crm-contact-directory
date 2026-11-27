import re

def validate_email(email: str) -> bool:
    if not email:
        return False
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))

def validate_phone(phone: str) -> bool:
    if not phone or phone.strip() == "":
        return True
    pattern = r"^\+?[0-9\s\-]{10,15}$"
    return bool(re.match(pattern, phone.strip()))
