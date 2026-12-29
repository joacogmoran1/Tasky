from src.utils.hasInvalidChars import hasInvalidChars


def validatePwd(pwd):
    return isinstance(pwd, str) and 8 <= len(pwd) <= 255 and not hasInvalidChars(pwd)