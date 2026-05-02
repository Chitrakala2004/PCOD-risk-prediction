console.log("JS loaded");

document.addEventListener("DOMContentLoaded", () => {

    /* ---------- REGISTER ---------- */
    const registerBtn = document.getElementById("registerBtn");
    if (registerBtn) {
        registerBtn.addEventListener("click", () => {

            const inputs = document.querySelectorAll(".card:nth-child(2) input");

            fetch("/register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    username: document.getElementById("regUsername").value.trim(),
                    email: document.getElementById("regEmail").value.trim(),
                    password: document.getElementById("registerPass").value.trim()
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    alert("Registered successfully!");
                    document.getElementById("regUsername").value = "";
                    document.getElementById("regEmail").value = "";
                    document.getElementById("registerPass").value = "";
                } else {
                    alert(data.msg || data.message || "Registration failed");
                }
            })
            .catch(err => {
                console.error(err);
                alert("Server error");
            });
        });
    }

    const startBtn = document.getElementById("startPrediction");

    if (startBtn) {
        startBtn.addEventListener("click", () => {
            console.log("Start Prediction clicked");
            window.location.href = "/predict";
        });
    }


    /* ---------- LOGIN ---------- */
    const loginBtn = document.getElementById("loginBtn");
    if (loginBtn) {
        loginBtn.addEventListener("click", () => {

            const username = document.getElementById("loginUsername").value.trim();
            const password = document.getElementById("loginPass").value.trim();

            if (username === "" || password === "") {
                alert("Please enter username and password");
                return;
            }

            fetch("/login", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    username: username,
                    password: password
                })
            })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    window.location.href = "/home";
                } else {
                    alert("Invalid username or password");
                }
            })
            .catch(err => {
                console.error(err);
                alert("Server error");
            });
        });
    }

}); // ✅ document.addEventListener CLOSED PROPERLY


/* ---------- PASSWORD TOGGLE ---------- */
function togglePassword(id, icon) {
    const input = document.getElementById(id);
    if (!input) return;

    if (input.type === "password") {
        input.type = "text";
        icon.classList.replace("fa-eye", "fa-eye-slash");
    } else {
        input.type = "password";
        icon.classList.replace("fa-eye-slash", "fa-eye");
    }
}
