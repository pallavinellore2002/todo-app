const API_BASE_URL = "http://127.0.0.1:8000/api";

const todoApp = document.getElementById("todo-app");
const loadingMessage = document.getElementById("auth-loading");
const todoList = document.getElementById("todo-list");
const todoForm = document.getElementById("todo-form");
const todoInput = document.getElementById("todo-input");
const appMessage = document.getElementById("app-message");
const completedCount = document.getElementById("completed-count");
const pendingCount = document.getElementById("pending-count");

function showMessage(message, isSuccess = false) {
    appMessage.textContent = message;
    appMessage.className = isSuccess ? "message success-message" : "message";
}

async function apiRequest(path, options = {}) {
    const response = await fetch(`${API_BASE_URL}${path}`, {
        ...options,
        credentials: "include",
        headers: options.headers || {},
    });

    if (response.status === 401) {
        window.location.replace("/signin/");
        throw new Error("Your sign-in session has ended.");
    }
    return response;
}

async function loadTodos() {
    const response = await apiRequest("/todos");
    if (!response.ok) throw new Error("Could not load your todos.");

    const todos = await response.json();
    todoList.replaceChildren();

    if (todos.length === 0) {
        const emptyState = document.createElement("li");
        emptyState.className = "empty-state";
        emptyState.textContent = "No tasks yet. Add your first one above.";
        todoList.appendChild(emptyState);
    } else {
        todos.forEach((todo, index) => createTodoElement(todo, index));
    }
    updateCounts(todos);
}

function createTodoElement(todo, index) {
    const listItem = document.createElement("li");
    listItem.className = `todo-item${todo.completed ? " is-completed" : ""}`;

    const number = document.createElement("span");
    number.className = "todo-number";
    number.textContent = `${index + 1}.`;

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = Boolean(todo.completed);
    checkbox.setAttribute("aria-label", `Mark ${todo.title} as ${todo.completed ? "pending" : "complete"}`);
    checkbox.addEventListener("change", async () => {
        try {
            await updateTodo(todo.id, { completed: checkbox.checked });
        } catch (error) {
            showMessage(error.message);
        }
    });

    const title = document.createElement("span");
    title.className = "todo-title";
    title.textContent = todo.title;

    const buttonContainer = document.createElement("div");
    buttonContainer.className = "todo-buttons";

    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.textContent = "Edit";
    editButton.className = "edit-button";
    editButton.addEventListener("click", async () => {
        const newTitle = window.prompt("Enter the new task name:", todo.title);
        if (newTitle === null) return;
        if (!newTitle.trim()) {
            showMessage("Task name cannot be empty.");
            return;
        }
        try {
            await updateTodo(todo.id, { title: newTitle.trim() });
        } catch (error) {
            showMessage(error.message);
        }
    });

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.textContent = "Delete";
    deleteButton.className = "delete-button";
    deleteButton.addEventListener("click", async () => {
        try {
            const response = await apiRequest(`/todos/${todo.id}`, { method: "DELETE" });
            if (!response.ok) throw new Error("Could not delete this task.");
            const result = await response.json();
            await loadTodos();
            showMessage(result.message || "Todo deleted successfully.", true);
        } catch (error) {
            showMessage(error.message);
        }
    });

    buttonContainer.append(editButton, deleteButton);
    listItem.append(number, checkbox, title, buttonContainer);
    todoList.appendChild(listItem);
}

async function addTodo(event) {
    event.preventDefault();
    const title = todoInput.value.trim();
    if (!title) {
        showMessage("Please enter a task.");
        return;
    }

    try {
        const response = await apiRequest("/todos", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title }),
        });
        if (!response.ok) throw new Error("Could not add this task.");
        todoInput.value = "";
        showMessage("");
        await loadTodos();
    } catch (error) {
        showMessage(error.message);
    }
}

async function updateTodo(todoId, changes) {
    const response = await apiRequest(`/todos/${todoId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(changes),
    });
    if (!response.ok) throw new Error("Could not update this task.");
    showMessage("");
    await loadTodos();
}

function updateCounts(todos) {
    const completed = todos.filter((todo) => todo.completed).length;
    completedCount.textContent = completed;
    pendingCount.textContent = todos.length - completed;
}

async function startTodoApp() {
    try {
        const response = await fetch(`${API_BASE_URL}/auth/me`, { credentials: "include" });
        if (response.status === 401) {
            window.location.replace("/signin/");
            return;
        }
        if (!response.ok) throw new Error("Could not verify your sign-in session.");

        const result = await response.json();
        document.getElementById("signed-in-name").textContent = result.user.name;
        loadingMessage.hidden = true;
        todoApp.hidden = false;
        await loadTodos();
    } catch (error) {
        loadingMessage.textContent = "Cannot connect to the Todo service. Please start the backend and refresh.";
        console.error(error);
    }
}

todoForm.addEventListener("submit", addTodo);

document.getElementById("logout-button").addEventListener("click", async () => {
    try {
        await fetch(`${API_BASE_URL}/auth/logout`, {
            method: "POST",
            credentials: "include",
        });
    } finally {
        window.location.replace("/signin/");
    }
});

startTodoApp();
