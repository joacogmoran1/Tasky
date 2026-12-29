export async function changePassword(current_pwd, new_pwd) {
    const response = await fetch("/api/account/change-password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ current_pwd, new_pwd })
    });

    return await response.json();
}

export async function deleteAccount(pwd) {
    const response = await fetch("/api/account/delete", {
        method: "DELETE",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pwd })
    });

    return await response.json();
}
