from src.utils.hasInvalidChars import hasInvalidChars


def validateName(name):
    return isinstance(name, str) and 3 <= len(name) <= 255 and not hasInvalidChars(name)