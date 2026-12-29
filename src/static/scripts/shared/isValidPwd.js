import { hasInvalidChars } from "./hasInvalidChars.js";


// Same rule as the server (src/utils/validatePwd.py)
export function isValidPwd(pwd) {
    const length = pwd.trim().length;
    return length >= 8 && length <= 255 && !hasInvalidChars(pwd);
}
