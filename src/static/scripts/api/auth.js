export async function signup(name, email, pwd) {
    const response = await fetch("/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, pwd })
    });

    return await response.json();
}

export async function login(email, pwd) {
    const response = await fetch("/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, pwd })
    });

    return await response.json();
}
