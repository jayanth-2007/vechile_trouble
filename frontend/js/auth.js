document.addEventListener("DOMContentLoaded", function () {
  const showLoginBtn = document.getElementById("showLoginBtn");
  const showRegisterBtn = document.getElementById("showRegisterBtn");
  const loginSection = document.getElementById("loginSection");
  const registerSection = document.getElementById("registerSection");

  function openLoginTab() {
    showLoginBtn.classList.add("active");
    showRegisterBtn.classList.remove("active");
    loginSection.classList.add("active");
    registerSection.classList.remove("active");
  }

  function openRegisterTab() {
    showRegisterBtn.classList.add("active");
    showLoginBtn.classList.remove("active");
    registerSection.classList.add("active");
    loginSection.classList.remove("active");
  }

  if (showLoginBtn) {
    showLoginBtn.addEventListener("click", openLoginTab);
  }

  if (showRegisterBtn) {
    showRegisterBtn.addEventListener("click", openRegisterTab);
  }

  const registerForm = document.getElementById("registerForm");
  if (registerForm) {
    registerForm.addEventListener("submit", async function (e) {
      e.preventDefault();

      const name = document.getElementById("registerName").value.trim();
      const email = document.getElementById("registerEmail").value.trim();
      const password = document.getElementById("registerPassword").value.trim();
      const registerMsg = document.getElementById("registerMsg");

      if (!name || !email || !password) {
        if (registerMsg) registerMsg.innerText = "Please fill all fields";
        return;
      }

      try {
        const response = await fetch(`${API_BASE}/api/register`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            name: name,
            email: email,
            password: password,
            role: "customer"
          })
        });

        const data = await response.json();

        if (registerMsg) {
          registerMsg.innerText = data.message || data.error || "Registration failed";
          registerMsg.style.color = data.success ? "green" : "red";
        }

        if (data.success) {
          registerForm.reset();
          setTimeout(() => {
            openLoginTab();
          }, 1000);
        }
      } catch (error) {
        if (registerMsg) {
          registerMsg.innerText = "Server connection error";
          registerMsg.style.color = "red";
        }
        console.error("Register error:", error);
      }
    });
  }

  const loginForm = document.getElementById("loginForm");
  if (loginForm) {
    loginForm.addEventListener("submit", async function (e) {
      e.preventDefault();

      const email = document.getElementById("loginEmail").value.trim();
      const password = document.getElementById("loginPassword").value.trim();
      const role = document.getElementById("loginRole").value;
      const loginMsg = document.getElementById("loginMsg");

      if (!email || !password || !role) {
        if (loginMsg) loginMsg.innerText = "Please fill all fields";
        return;
      }

      try {
        const response = await fetch(`${API_BASE}/api/login`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            email: email,
            password: password,
            role: role
          })
        });

        const data = await response.json();

        if (loginMsg) {
          loginMsg.innerText = data.message || data.error || "Login failed";
          loginMsg.style.color = data.success ? "green" : "red";
        }

        if (data.success) {
          localStorage.setItem("vehicleTroubleUser", JSON.stringify(data.user));

          if (role === "customer") {
            window.location.href = "customer.html";
          } else if (role === "mechanic") {
            window.location.href = "mechanic.html";
          } else {
            window.location.href = "admin.html";
          }
        }
      } catch (error) {
        if (loginMsg) {
          loginMsg.innerText = "Server connection error";
          loginMsg.style.color = "red";
        }
        console.error("Login error:", error);
      }
    });
  }
});

function logout() {
  localStorage.removeItem("vehicleTroubleUser");
  window.location.href = "index.html";
}