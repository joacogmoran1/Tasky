import { changePassword, deleteAccount } from "../api/config.js";
import { loadSessions } from "./sessions.js";
import { isValidPwd } from "../shared/isValidPwd.js";
import { setFormDisabled } from "../shared/setFormDisabled.js";
import { showFormError } from "../shared/showFormError.js";
import { showFormSuccess } from "../shared/showFormSuccess.js";


const configForm = document.querySelector("#config-pwd-form");
const deleteForm = document.querySelector("#config-delete-form");


const changePwd = async (event) => {
    event.preventDefault();

    const card = configForm.parentElement;
    const [current_pwd, new_pwd] = event.target.elements;
    const sanitizedCurrentPwd = current_pwd.value.trim();
    const sanitizedNewPwd = new_pwd.value.trim();


    if (!isValidPwd(sanitizedCurrentPwd)) return showFormError("Current password is incorrect", card);
    if (!isValidPwd(sanitizedNewPwd)) return showFormError("New password must be between 8 and 255 characters.", card);

    setFormDisabled(configForm, true);

    try {
        const response = await changePassword(sanitizedCurrentPwd, sanitizedNewPwd);
        if (!response.state) showFormError(response.message, card);
        else {
            showFormSuccess(response.message, card)
            current_pwd.value = "";
            new_pwd.value = "";
            // The change closed the other sessions
            await loadSessions();
        }
    } catch (error) {
        console.error(error.message)
        showFormError("Ups! Something went wrong.", card)
    } finally {
        setFormDisabled(configForm, false);
    }

}

const deleteUser = async (event) => {
    event.preventDefault();

    const card = deleteForm.parentElement;
    const [pwd] = event.target.elements;
    const sanitizedPwd = pwd.value.trim();

    if (!isValidPwd(sanitizedPwd)) return showFormError("Password is incorrect", card);

    setFormDisabled(deleteForm, true);

    try {
        const response = await deleteAccount(sanitizedPwd);
        if (!response.state) showFormError(response.message, card);
        else window.location.href = "/login";
    } catch (error) {
        console.error(error.message);
        showFormError("Ups! Something went wrong.", card);
    } finally {
        setFormDisabled(deleteForm, false);
    }
}

configForm.addEventListener(
    "submit", async (event) => {
        await changePwd(event);
    }
)

deleteForm.addEventListener(
    "submit", async (event) => {
        await deleteUser(event);
    }
)
