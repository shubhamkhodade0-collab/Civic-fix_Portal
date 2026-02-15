/* ================= GLOBAL STATE ================= */
let currentUser = null;
let isDeveloper = false;

let users = JSON.parse(localStorage.getItem("users")) || [];

/* ================= NAVIGATION ================= */
function showSection(id) {
    document.querySelectorAll(".content-section").forEach(sec =>
        sec.classList.remove("active")
    );
    document.getElementById(id).classList.add("active");
}

/* ================= MODAL ================= */
const modal = document.getElementById("popup-modal");
const modalMsg = document.getElementById("popup-message");

document.querySelector(".close-button").onclick = () => {
    modal.classList.remove("active");
};

function showPopup(msg) {
    modalMsg.textContent = msg;
    modal.classList.add("active");
}

/* ================= REGISTER ================= */
document.getElementById("register-form").addEventListener("submit", function (e) {
    e.preventDefault();

    const name = document.getElementById("reg-name").value.trim();
    const email = document.getElementById("reg-email").value.trim();
    const password = document.getElementById("reg-password").value.trim();

    if (!name || !email || !password) {
        showPopup("Please fill all fields.");
        return;
    }

    if (users.some(u => u.email === email)) {
        showPopup("User already registered.");
        return;
    }

    users.push({ name, email, password });
    localStorage.setItem("users", JSON.stringify(users));

    this.reset();
    showPopup("Registration successful. Please login.");
    showSection("login");
});

/* ================= USER LOGIN ================= */
document.getElementById("login-form").addEventListener("submit", function (e) {
    e.preventDefault();

    const email = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    const user = users.find(
        u => u.email === email && u.password === password
    );

    if (!user) {
        showPopup("Invalid email or password.");
        return;
    }

    currentUser = user;
    isDeveloper = false;

    const loginBtn = document.querySelector(".main-nav button:nth-child(5)");
    loginBtn.textContent = "Logout";
    loginBtn.onclick = logout;

    showPopup("Login successful.");
    showSection("home");
});

/* ================= DEVELOPER LOGIN ================= */
function developerLogin() {
    const devId = prompt("Enter Developer ID:");
    const devPass = prompt("Enter Developer Password:");

    if (!devId || !devPass) {
        showPopup("Developer login cancelled.");
        return;
    }

    if (devId === "admin" && devPass === "admin123") {
        currentUser = { email: "developer@civicfix" };
        isDeveloper = true;

        const loginBtn = document.querySelector(".main-nav button:nth-child(5)");
        loginBtn.textContent = "Logout";
        loginBtn.onclick = logout;

        showPopup("Developer logged in successfully.");
        showSection("report-status");
    } else {
        showPopup("Invalid developer credentials.");
    }
}

/* ================= LOGOUT ================= */
function logout() {
    currentUser = null;
    isDeveloper = false;

    const loginBtn = document.querySelector(".main-nav button:nth-child(5)");
    loginBtn.textContent = "Login";
    loginBtn.onclick = () => showSection("login");

    showPopup("Logged out successfully.");
    showSection("home");
}

/* ================= POTHOLE REPORT (CONNECTED TO PYTHON) ================= */
document.getElementById("pothole-report-form").addEventListener("submit", async function (e) {
    e.preventDefault();

    if (!currentUser || isDeveloper) {
        showPopup("Please login as a user to submit a report.");
        return;
    }

    const formData = new FormData(this);

    try {
        const res = await fetch("/report-pothole", {
            method: "POST",
            body: formData
        });

        if (!res.ok) {
            const text = await res.text();
            console.error("Server returned:", text);
            showPopup("Server error occurred.");
            return;
        }

        const data = await res.json();
        showPopup("✅ Report Submitted Successfully!\n\nYour Report ID: " + data.report_id);
        this.reset();

    } catch (err) {
        console.error(err);
        showPopup("Server error while submitting pothole report.");
    }
});


/* ================= OVERBRIDGE REQUEST (CONNECTED TO PYTHON) ================= */
document.getElementById("overbridge-request-form").addEventListener("submit", async function (e) {
    e.preventDefault();

    if (!currentUser || isDeveloper) {
        showPopup("Please login as a user to submit a request.");
        return;
    }

    const formData = new FormData(this);

    try {
        const res = await fetch("/request-overbridge", {
            method: "POST",
            body: formData
        });

        if (!res.ok) {
            const text = await res.text();
            console.error("Server returned:", text);
            showPopup("Server error occurred.");
            return;
        }

        const data = await res.json();
        showPopup("✅ Report Submitted Successfully!\n\nYour Report ID: " + data.report_id);
        this.reset();

    } catch (err) {
        console.error(err);
        showPopup("Server error while submitting overbridge request.");
    }
});
