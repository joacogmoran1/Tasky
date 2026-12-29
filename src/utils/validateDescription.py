from src.utils.hasInvalidChars import hasInvalidChars


# The description is optional, so an empty text is valid
def validateDescription(description):
    return isinstance(description, str) and len(description) <= 255 and not hasInvalidChars(description)
