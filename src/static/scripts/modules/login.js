import { login } from "../api/auth.js";
import { setFormDisabled } from "../shared/setFormDisabled.js";
import { showFormError } from "../shared/showFormError.js";


const loginForm = document.querySelector("#login-form");


const loginUser = async (event) => {
    event.preventDefault();

    const card = loginForm.parentElement;
    const [email, pwd] = event.target.elements;
    const sanitizedEmail = email.value.trim().toLowerCase();
    const sanitizedPwd = pwd.value.trim();
    
    setFormDisabled(loginForm, true);

    try {
        const response = await login(sanitizedEmail, sanitizedPwd);
        if (!response.state) showFormError(response.message, card);
        else window.location.href = response.redirect;
    } catch (error) {
        console.error(error.message);
        showFormError("Ups! Something went wrong.", card);
    } finally {
        setFormDisabled(loginForm, false);
    }

}


loginForm.addEventListener(
    "submit", async (event) => {
        await loginUser(event)
    }
);