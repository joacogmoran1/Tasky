import { hasInvalidChars } from "./hasInvalidChars.js";


// Same rule as the server (src/utils/validateName.py)
export function isValidName(name) {
    return name.length >= 3 && name.length <= 255 && !hasInvalidChars(name);
}
