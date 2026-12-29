# The order matters: Edge and Opera also say "Chrome", and Chrome also says "Safari"
BROWSERS = [
    ("Edg", "Edge"), ("OPR/", "Opera"), ("SamsungBrowser", "Samsung Internet"),
    ("Firefox", "Firefox"), ("FxiOS", "Firefox"),
    ("Chrome", "Chrome"), ("CriOS", "Chrome"), ("Safari", "Safari"),
]

# Android also says "Linux", and the iPhone and iPad also say "Mac OS X"
SYSTEMS = [
    ("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"),
    ("Windows", "Windows"), ("Mac OS X", "Mac"), ("CrOS", "ChromeOS"), ("Linux", "Linux"),
]


def find_name(options, user_agent):
    for text, name in options:
        if text in user_agent:
            return name
    return None


# Turns the User-Agent of the browser into a short text, such as "Chrome on Windows"
def getDevice(user_agent):
    browser = find_name(BROWSERS, user_agent)
    system = find_name(SYSTEMS, user_agent)

    if browser and system:
        return f"{browser} on {system}"
    return browser or system or "Unknown device"
