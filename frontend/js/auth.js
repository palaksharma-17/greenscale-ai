// ============================================================
// GREEN SCALE AI
// AUTHENTICATION JAVASCRIPT
// ============================================================


// ============================================================
// GET HTML ELEMENTS
// ============================================================

const authForm =
    document.getElementById("authForm");

const loginTab =
    document.getElementById("loginTab");

const signupTab =
    document.getElementById("signupTab");

const authTitle =
    document.getElementById("authTitle");

const authSubtitle =
    document.getElementById("authSubtitle");

const authSubmit =
    document.getElementById("authSubmit");

const nameGroup =
    document.getElementById("nameGroup");

const confirmGroup =
    document.getElementById("confirmGroup");

const fullName =
    document.getElementById("fullName");

const email =
    document.getElementById("email");

const password =
    document.getElementById("password");

const confirmPassword =
    document.getElementById("confirmPassword");

const authMessage =
    document.getElementById("authMessage");


// ============================================================
// CURRENT MODE
// ============================================================

let currentMode =
    new URLSearchParams(
        window.location.search
    ).get("mode") === "signup"
        ? "signup"
        : "login";


// ============================================================
// SHOW MESSAGE
// ============================================================

function showMessage(message, type) {

    authMessage.textContent =
        message;

    authMessage.className =
        "message show";


    if (type === "success") {

        authMessage.style.background =
            "#e8f7ee";

        authMessage.style.color =
            "#176b43";

    } else {

        authMessage.style.background =
            "#fff4dc";

        authMessage.style.color =
            "#805b12";
    }
}


// ============================================================
// CHANGE LOGIN / SIGNUP MODE
// ============================================================

function setMode(mode) {

    currentMode =
        mode;


    const signingUp =
        mode === "signup";


    // --------------------------------------------------------
    // Update tabs
    // --------------------------------------------------------

    loginTab.classList.toggle(
        "active",
        !signingUp
    );

    signupTab.classList.toggle(
        "active",
        signingUp
    );


    loginTab.setAttribute(
        "aria-pressed",
        String(!signingUp)
    );

    signupTab.setAttribute(
        "aria-pressed",
        String(signingUp)
    );


    // --------------------------------------------------------
    // Show / hide signup fields
    // --------------------------------------------------------

    nameGroup.classList.toggle(
        "hidden",
        !signingUp
    );

    confirmGroup.classList.toggle(
        "hidden",
        !signingUp
    );


    // --------------------------------------------------------
    // Required fields
    // --------------------------------------------------------

    fullName.required =
        signingUp;

    confirmPassword.required =
        signingUp;


    // --------------------------------------------------------
    // Password autocomplete
    // --------------------------------------------------------

    password.autocomplete =
        signingUp
            ? "new-password"
            : "current-password";


    // --------------------------------------------------------
    // Heading
    // --------------------------------------------------------

    authTitle.textContent =
        signingUp
            ? "Create your account"
            : "Welcome back";


    authSubtitle.textContent =
        signingUp
            ? "Get started with GreenScale AI."
            : "Log in to continue to your dashboard.";


    // --------------------------------------------------------
    // Submit button
    // --------------------------------------------------------

    authSubmit.textContent =
        signingUp
            ? "Create account"
            : "Login";


    // --------------------------------------------------------
    // Clear previous message
    // --------------------------------------------------------

    authMessage.className =
        "message";

    authMessage.textContent =
        "";


    confirmPassword.setCustomValidity("");
}


// ============================================================
// LOGIN TAB
// ============================================================

loginTab.addEventListener(
    "click",
    () => {

        setMode("login");


        window.history.replaceState(
            {},
            "",
            "/auth?mode=login"
        );
    }
);


// ============================================================
// SIGNUP TAB
// ============================================================

signupTab.addEventListener(
    "click",
    () => {

        setMode("signup");


        window.history.replaceState(
            {},
            "",
            "/auth?mode=signup"
        );
    }
);


// ============================================================
// PASSWORD VALIDATION
// ============================================================

function validatePasswords() {

    if (
        currentMode === "signup" &&
        confirmPassword.value !==
            password.value
    ) {

        confirmPassword.setCustomValidity(
            "Passwords do not match."
        );

        return false;
    }


    confirmPassword.setCustomValidity(
        ""
    );


    return true;
}


password.addEventListener(
    "input",
    validatePasswords
);


confirmPassword.addEventListener(
    "input",
    validatePasswords
);


// ============================================================
// FORM SUBMISSION
// ============================================================

authForm.addEventListener(
    "submit",
    async (event) => {

        event.preventDefault();


        // ----------------------------------------------------
        // Validate password confirmation
        // ----------------------------------------------------

        if (!validatePasswords()) {

            confirmPassword.reportValidity();

            return;
        }


        // ----------------------------------------------------
        // Disable submit button
        // ----------------------------------------------------

        authSubmit.disabled =
            true;


        authSubmit.textContent =
            currentMode === "signup"
                ? "Creating account..."
                : "Logging in...";


        try {

            // ------------------------------------------------
            // Select FastAPI endpoint
            // ------------------------------------------------

            const endpoint =
                currentMode === "signup"
                    ? "/auth/signup"
                    : "/auth/login";


            // ------------------------------------------------
            // Prepare request data
            // ------------------------------------------------

            const body =
                currentMode === "signup"
                    ? {
                        full_name:
                            fullName.value.trim(),

                        email:
                            email.value.trim(),

                        password:
                            password.value
                    }
                    : {
                        email:
                            email.value.trim(),

                        password:
                            password.value
                    };


            // ------------------------------------------------
            // Send request to FastAPI
            // ------------------------------------------------

            const response =
                await fetch(
                    endpoint,
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(body)
                    }
                );


            // ------------------------------------------------
            // Read response
            // ------------------------------------------------

            let data;

            try {

                data =
                    await response.json();

            } catch {

                throw new Error(
                    "The server returned an invalid response."
                );
            }


            // ------------------------------------------------
            // Handle backend error
            // ------------------------------------------------

            if (!response.ok) {

                let errorMessage =
                    "Authentication failed.";


                if (typeof data.detail === "string") {

                    errorMessage =
                        data.detail;

                } else if (Array.isArray(data.detail)) {

                    errorMessage =
                        data.detail
                            .map(
                                item =>
                                    item.msg ||
                                    "Invalid input."
                            )
                            .join(", ");
                }


                throw new Error(
                    errorMessage
                );
            }


            // ------------------------------------------------
            // Make sure user data exists
            // ------------------------------------------------

            if (!data.user) {

                throw new Error(
                    "Authentication succeeded, but user information was not returned."
                );
            }


            // ------------------------------------------------
            // Store user information
            //
            // IMPORTANT:
            // Password is NOT stored.
            // ------------------------------------------------

            sessionStorage.setItem(
                "greenscaleUser",
                JSON.stringify(
                    data.user
                )
            );


            // ------------------------------------------------
            // Show success
            // ------------------------------------------------

            showMessage(
                currentMode === "signup"
                    ? "Account created successfully. Opening the dashboard..."
                    : "Login successful. Opening the dashboard...",
                "success"
            );


            // ------------------------------------------------
            // Redirect to dashboard
            // ------------------------------------------------

            setTimeout(
                () => {

                    window.location.href =
                        "/dashboard";

                },
                700
            );


        } catch (error) {

            // ------------------------------------------------
            // Display error
            // ------------------------------------------------

            showMessage(
                error.message ||
                "Something went wrong. Please try again.",
                "error"
            );


        } finally {

            // ------------------------------------------------
            // Re-enable button
            // ------------------------------------------------

            authSubmit.disabled =
                false;


            authSubmit.textContent =
                currentMode === "signup"
                    ? "Create account"
                    : "Login";
        }
    }
);


// ============================================================
// INITIALIZE PAGE
// ============================================================

setMode(
    currentMode
);