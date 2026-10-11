const API_BASE_URL = "http://127.0.0.1:8000/api";

const signupForm = document.getElementById("signup-form");
const signupButton = document.getElementById("signup-button");
const signupMessage = document.getElementById("signup-message");

function readableError(payload, fallback) {
    if (typeof payload?.detail === "string") return payload.detail;
    if (Array.isArray(payload?.detail)) return payload.detail.map((item) => item.msg).join(". ");
    return fallback;
}

signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    signupMessage.textContent = "";
    signupButton.disabled = true;
    signupButton.textContent = "Creating account…";

    const formData = new FormData(signupForm);
    const payload = {
        name: formData.get("name").trim(),
        email: formData.get("email").trim(),
        password: formData.get("password"),
    };

    try {
        const response = await fetch(`${API_BASE_URL}/auth/signup`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const result = await response.json();
        if (!response.ok) {
            throw new Error(readableError(result, "Could not create your account."));
        }
        window.location.assign("/signin/?registered=1");
    } catch (error) {
        signupMessage.textContent = error.message || "Could not connect to the Todo service.";
        signupButton.disabled = false;
        signupButton.textContent = "Sign up";
    }
});
