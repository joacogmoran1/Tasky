import re


# PostgreSQL cannot store the NUL character, and half of a surrogate pair cannot be encoded as UTF-8
def hasInvalidChars(text):
    return re.search(r"[\x00\ud800-\udfff]", text) is not None
