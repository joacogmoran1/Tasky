import re


def validateEmail(email):
    if not isinstance(email, str) or len(email) > 255:
        return False

    pattern = r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*@(gmail\.com|outlook\.com)"
    return re.fullmatch(pattern, email, re.IGNORECASE) is not None