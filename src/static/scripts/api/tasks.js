export async function getTasks() {
    const response = await fetch("/api/tasks/getall");
    return await response.json();
}

export async function createTask(name, description) {
    const response = await fetch("/api/tasks/create", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, description })
    });

    return await response.json();
}

export async function updateTask(id, name, description) {
    const response = await fetch("/api/tasks/update", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id, name, description })
    });

    return await response.json();
}

export async function deleteTask(id) {
    const response = await fetch("/api/tasks/delete", {
        method: "DELETE",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id })
    });

    return await response.json();
}
