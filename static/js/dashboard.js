function toggleMenu() {
    document.getElementById("navLinks").classList.toggle("show");
}

function logout() {
    window.location.href = "/logout";
}

function logout() {
    localStorage.removeItem("isLoggedIn");
    window.location.href = "/login";
}

function logout() {
    localStorage.removeItem("isLoggedIn");
    window.location.href = "/thankyou";
}
