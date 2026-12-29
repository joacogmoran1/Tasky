export function isValidPwd(pwd) {
    const length = pwd.trim().length;
    return length >= 8 && length <= 255;
}
