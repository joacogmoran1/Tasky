import { closeSession, getSessions } from "../api/config.js";
import { showFormError } from "../shared/showFormError.js";
import { showFormSuccess } from "../shared/showFormSuccess.js";


const card = document.querySelector("#sessions-card");
const list = document.querySelector("#sessions-list");


const createItem = ({ id, device, created_at, current }) => {
    const deviceSpan = document.createElement("span");
    deviceSpan.classList.add("session-device");
    deviceSpan.textContent = device;

    const dateSpan = document.createElement("span");
    dateSpan.classList.add("session-date");
    dateSpan.textContent = `Logged in: ${new Date(created_at).toLocaleString()}`;

    const info = document.createElement("div");
    info.classList.add("session-info");
    info.append(deviceSpan, dateSpan);

    const item = document.createElement("li");
    item.classList.add("session-item");
    item.append(info);

    // The current session is closed with the log out button
    if (current) {
        const currentSpan = document.createElement("span");
        currentSpan.classList.add("session-current");
        currentSpan.textContent = "This device";
        item.append(currentSpan);
        return item;
    }

    const closeButton = document.createElement("button");
    closeButton.type = "button";
    closeButton.classList.add("session-close-button");
    closeButton.ariaLabel = `Close session: ${device}`;
    closeButton.textContent = "Close";
    closeButton.addEventListener("click", () => removeSession(id, item, closeButton));
    item.append(closeButton);
    return item;
}

const removeSession = async (id, item, closeButton) => {
    closeButton.disabled = true;

    try {
        const response = await closeSession(id);
        if (response.state) {
            item.remove();
            return showFormSuccess(response.message, card);
        }
        showFormError(response.message, card);
    } catch (error) {
        console.error(error.message);
        showFormError("Ups! Something went wrong.", card);
    }

    closeButton.disabled = false;
}

export const loadSessions = async () => {
    try {
        const response = await getSessions();
        if (!response.state) return showFormError(response.message, card);

        list.replaceChildren(...response.data.map(createItem));
    } catch (error) {
        console.error(error.message);
        showFormError("Ups! Something went wrong.", card);
    }
}

loadSessions();
