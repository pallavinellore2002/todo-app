const API_BASE_URL = "http://127.0.0.1:8000/api";

const signinForm = document.getElementById("signin-form");
const signinButton = document.getElementById("signin-button");
const signinMessage = document.getElementById("signin-message");
const signupSuccess = document.getElementById("signup-success");

function readableError(payload, fallback) {
    if (typeof payload?.detail === "string") return payload.detail;
    if (Array.isArray(payload?.detail)) return payload.detail.map((item) => item.msg).join(". ");
    return fallback;
}

if (new URLSearchParams(window.location.search).get("registered") === "1") {
    signupSuccess.hidden = false;
}

signinForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    signinMessage.textContent = "";
    signinButton.disabled = true;
    signinButton.textContent = "Signing in…";

    const formData = new FormData(signinForm);
    const payload = {
        email: formData.get("email").trim(),
        password: formData.get("password"),
    };

    try {
        const response = await fetch(`${API_BASE_URL}/auth/signin`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const result = await response.json();
        if (!response.ok) {
            throw new Error(readableError(result, "Could not sign in."));
        }
        window.location.assign("/todo-app/");
    } catch (error) {
        signinMessage.textContent = error.message || "Could not connect to the Todo service.";
        signinButton.disabled = false;
        signinButton.textContent = "Sign in";
    }
});
