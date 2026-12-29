// Same rule as the server (src/utils/validateEmail.py)
export function isValidEmail(email) {
    const pattern = /^[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*@(gmail\.com|outlook\.com)$/i;
    return pattern.test(email);
}
