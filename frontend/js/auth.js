// Authentication & Shared Utilities
document.addEventListener("DOMContentLoaded", function () {
    // Auth tabs switches
    const showLoginBtn = document.getElementById("showLoginBtn");
    const showRegisterBtn = document.getElementById("showRegisterBtn");
    
    // Auto toggle tab if #register hash is present
    if (window.location.hash === "#register" && showRegisterBtn) {
        showRegisterBtn.click();
    }

    // Register Form Handler
    const registerForm = document.getElementById("registerForm");
    if (registerForm) {
        registerForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const name = document.getElementById("registerName").value.trim();
            const email = document.getElementById("registerEmail").value.trim();
            const password = document.getElementById("registerPassword").value.trim();
            const msgEl = document.getElementById("registerMsg");

            if (!name || !email || !password) {
                showToast("Please fill all registration fields", "danger");
                return;
            }

            try {
                const response = await fetch(`${API_BASE}/api/register`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ name, email, password, role: "customer" })
                });
                const data = await response.json();
                
                if (data.success) {
                    showToast("Account registered successfully! Please login.", "success");
                    if (msgEl) {
                        msgEl.innerText = "Registration successful! Redirecting to login tab...";
                        msgEl.className = "text-success text-center mt-2";
                    }
                    registerForm.reset();
                    setTimeout(() => {
                        if (showLoginBtn) {
                            showLoginBtn.click();
                        }
                    }, 1500);
                } else {
                    showToast(data.message || "Registration failed", "danger");
                    if (msgEl) {
                        msgEl.innerText = data.message || "Registration failed";
                        msgEl.className = "text-danger text-center mt-2";
                    }
                }
            } catch (err) {
                console.error("Register error:", err);
                showToast("Connection to authentication server failed", "danger");
            }
        });
    }

    // Login Form Handler
    const loginForm = document.getElementById("loginForm");
    if (loginForm) {
        loginForm.addEventListener("submit", async function (e) {
            e.preventDefault();
            const email = document.getElementById("loginEmail").value.trim();
            const password = document.getElementById("loginPassword").value.trim();
            const role = document.getElementById("loginRole").value;
            const msgEl = document.getElementById("loginMsg");

            if (!email || !password || !role) {
                showToast("Please fill all login fields", "danger");
                return;
            }

            try {
                const response = await fetch(`${API_BASE}/api/login`, {
                    method: "POST",
                    credentials: "include",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ email, password, role })
                });
                const data = await response.json();

                if (data.success) {
                    showToast(data.message || "Login successful!", "success");
                    localStorage.setItem("vehicleTroubleUser", JSON.stringify(data.user));
                    
                    if (msgEl) {
                        msgEl.innerText = "Login successful! Redirecting...";
                        msgEl.className = "text-success text-center mt-2";
                    }

                    setTimeout(() => {
                        if (role === "customer") {
                            window.location.href = "customer.html";
                        } else if (role === "mechanic") {
                            window.location.href = "mechanic.html";
                        } else if (role === "admin") {
                            window.location.href = "admin.html";
                        }
                    }, 800);
                } else {
                    showToast(data.message || "Invalid credentials", "danger");
                    if (msgEl) {
                        msgEl.innerText = data.message || "Invalid credentials";
                        msgEl.className = "text-danger text-center mt-2";
                    }
                }
            } catch (err) {
                console.error("Login error:", err);
                showToast("Connection to authentication server failed", "danger");
            }
        });
    }

    // Theme toggle shared logic
    const themeBtn = document.getElementById("themeToggleBtn");
    if (themeBtn) {
        if (localStorage.getItem("theme") === "light") {
            document.body.classList.add("light-theme");
            themeBtn.innerHTML = '<i class="fa-solid fa-sun"></i>';
        }
        themeBtn.addEventListener("click", function () {
            document.body.classList.toggle("light-theme");
            const isLight = document.body.classList.contains("light-theme");
            localStorage.setItem("theme", isLight ? "light" : "dark");
            themeBtn.innerHTML = isLight ? '<i class="fa-solid fa-sun"></i>' : '<i class="fa-solid fa-moon"></i>';
        });
    }
});

// Helper: Custom Toast Notification
function showToast(message, type = "success") {
    let container = document.getElementById("toast-container-custom");
    if (!container) {
        container = document.createElement("div");
        container.id = "toast-container-custom";
        document.body.appendChild(container);
    }
    
    const toast = document.createElement("div");
    toast.className = "toast-custom";
    
    // Set border color based on status type
    if (type === "success") {
        toast.style.borderLeftColor = "var(--secondary)";
    } else if (type === "danger") {
        toast.style.borderLeftColor = "var(--danger)";
    } else if (type === "warning") {
        toast.style.borderLeftColor = "var(--warning)";
    }
    
    toast.innerHTML = `
        <div class="d-flex align-items-center">
            <span class="me-2"><i class="fa-solid ${type === "success" ? "fa-circle-check text-success" : type === "danger" ? "fa-circle-xmark text-danger" : "fa-triangle-exclamation text-warning"}"></i></span>
            <div>${message}</div>
        </div>
    `;
    
    container.appendChild(toast);
    
    // Auto-remove toast
    setTimeout(() => {
        toast.style.animation = "slideInCustom 0.3s reverse forwards";
        setTimeout(() => {
            toast.remove();
        }, 300);
    }, 3500);
}

// Global: Logout Function
function logout() {
    localStorage.removeItem("vehicleTroubleUser");
    fetch(`${API_BASE}/api/logout`, { method: "POST", credentials: "include" })
        .catch(() => {});
    window.location.href = "index.html";
}
