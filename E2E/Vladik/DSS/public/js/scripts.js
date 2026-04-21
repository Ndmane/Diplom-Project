$(function () {
    // Logout functionality (works on all pages)
    $("#logoutBtn").on("click", () => {
        if (confirm("Are you sure you want to log out?")) {
            localStorage.removeItem("token");
            window.location.href = "login.html";
        }
    });

    // Author Info button click event (works on dashboard.html)
    $(".author-btn").on("click", function () {
        window.location.href = "author.html";
    });

    // Access Control for protected pages
    const protectedPages = ["dashboard.html", "predictor.html", "registered-user.html", "moderator.html"];
    const currentPath = window.location.pathname.split("/").pop();

    if (protectedPages.includes(currentPath)) {
        const token = localStorage.getItem("token");
        console.log("Current token:", token);

        if (!token) {
            alert("No session found! Please log in.");
            window.location.href = "login.html";
            return;
        }

        try {
            const decoded = jwt_decode(token);
            const currentTime = Math.floor(Date.now() / 1000);
            if (decoded.exp && decoded.exp < currentTime) {
                alert("Session expired! Please log in again.");
                localStorage.removeItem("token");
                window.location.href = "login.html";
                return;
            }
            console.log("Token decoded successfully for user:", decoded.username);
        } catch (error) {
            console.error("Token decoding failed:", error);
            alert("Invalid token! Please log in again.");
            localStorage.removeItem("token");
            window.location.href = "login.html";
            return;
        }
    }

    // Login button click event (for login.html)
    $(document).on("click", "#loginBtn", () => {
        const username = $("#username").val().trim();
        const password = $("#password").val().trim();

        if (!username || !password) {
            $("#errorMsg").text("Please enter both username and password").removeClass("hidden");
            return;
        }

        $.ajax({
            url: "/login",
            method: "POST",
            contentType: "application/json",
            data: JSON.stringify({ username, password }),
            success: (response) => {
                localStorage.setItem("token", response.token);
                const decoded = jwt_decode(response.token);
                console.log("Login successful, user role:", decoded.role);

                switch (decoded.role) {
                    case 1:
                        window.location.href = "dashboard.html";
                        break;
                    case 2:
                        window.location.href = "registered-user.html";
                        break;
                    case 3:
                        window.location.href = "moderator.html";
                        break;
                    default:
                        window.location.href = "unauthorized.html";
                }
            },
            error: (xhr) => {
                $("#errorMsg").text(xhr.responseJSON?.error || "Invalid credentials").removeClass("hidden");
            }
        });
    });
});