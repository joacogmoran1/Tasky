import { jsonHeaders } from "../shared/jsonHeaders.js";


export async function changePassword(current_pwd, new_pwd) {
    const response = await fetch("/api/account/change-password", {
        method: "POST",
        headers: jsonHeaders(),
        body: JSON.stringify({ current_pwd, new_pwd })
    });

    return await response.json();
}

export async function getSessions() {
    const response = await fetch("/api/account/sessions/getall");
    return await response.json();
}

export async function closeSession(id) {
    const response = await fetch("/api/account/sessions/delete", {
        method: "DELETE",
        headers: jsonHeaders(),
        body: JSON.stringify({ id })
    });

    return await response.json();
}

export async function deleteAccount(pwd) {
    const response = await fetch("/api/account/delete", {
        method: "DELETE",
        headers: jsonHeaders(),
        body: JSON.stringify({ pwd })
    });

    return await response.json();
}
