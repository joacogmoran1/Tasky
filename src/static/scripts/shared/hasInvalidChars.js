// Same rule as the server (src/utils/hasInvalidChars.py)
// With the "u" flag, complete pairs such as emojis do not match
export function hasInvalidChars(text) {
    return /[\0\ud800-\udfff]/u.test(text);
}
