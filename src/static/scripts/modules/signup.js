import { signup } from "../api/auth.js";
import { isValidEmail } from "../shared/isValidEmail.js";
import { isValidName } from "../shared/isValidName.js";
import { isValidPwd } from "../shared/isValidPwd.js";
import { setFormDisabled } from "../shared/setFormDisabled.js";
import { showFormError } from "../shared/showFormError.js";
import { showFormSuccess } from "../shared/showFormSuccess.js";


const signupForm = document.querySelector("#signup-form");


const signupUser = async (event) => {
    event.preventDefault();

    const card = signupForm.parentElement;
    const [name, email, pwd] = event.target.elements;
    const sanitizedName = name.value.trim();
    const sanitizedEmail = email.value.trim().toLowerCase();
    const sanitizedPwd = pwd.value.trim();

    if (!isValidName(sanitizedName)) return showFormError("Name must be between 3 and 255 characters.", card);
    if (!isValidEmail(sanitizedEmail)) return showFormError("Enter a valid Gmail or Outlook email address.", card);
    if (!isValidPwd(sanitizedPwd)) return showFormError("Password must be between 8 and 255 characters.", card);

    setFormDisabled(signupForm, true);

    try {
        const response = await signup(sanitizedName, sanitizedEmail, sanitizedPwd);
        if (!response.state) showFormError(response.message, card);
        else {
            showFormSuccess(response.message, card);
            name.value = "";
            email.value = "";
            pwd.value = "";
        }
    } catch (error) {
        console.error(error.message);
        showFormError("Ups! Something went wrong.", card);
    } finally {
        setFormDisabled(signupForm, false);
    }

}


signupForm.addEventListener(
    "submit", async (event) => {
        await signupUser(event)
    }
);