
// ========================================
// PORTFOLIO BUILDER - MAIN JAVASCRIPT
// ========================================


// Wait until the page is loaded
document.addEventListener("DOMContentLoaded", function () {


    // ====================================
    // MOBILE NAVIGATION
    // ====================================

    const menuToggle = document.getElementById("menuToggle");
    const navMenu = document.getElementById("navMenu");

    if (menuToggle && navMenu) {

        menuToggle.addEventListener("click", function () {

            navMenu.classList.toggle("show");

            const icon = menuToggle.querySelector("i");

            if (icon) {

                if (navMenu.classList.contains("show")) {
                    icon.classList.remove("fa-bars");
                    icon.classList.add("fa-times");
                } else {
                    icon.classList.remove("fa-times");
                    icon.classList.add("fa-bars");
                }

            }

        });


        // Close menu after clicking a navigation link
        const navLinks = navMenu.querySelectorAll("a");

        navLinks.forEach(function (link) {

            link.addEventListener("click", function () {

                navMenu.classList.remove("show");

                const icon = menuToggle.querySelector("i");

                if (icon) {
                    icon.classList.remove("fa-times");
                    icon.classList.add("fa-bars");
                }

            });

        });

    }


    // ====================================
    // CLOSE ALERT MESSAGES
    // ====================================

    const closeButtons = document.querySelectorAll(".close-alert");

    closeButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            const alert = button.closest(".alert");

            if (alert) {
                alert.remove();
            }

        });

    });


    // ====================================
    // AUTO HIDE FLASH MESSAGES
    // ====================================

    const alerts = document.querySelectorAll(".alert");

    alerts.forEach(function (alert) {

        setTimeout(function () {

            alert.style.transition = "opacity 0.5s ease";
            alert.style.opacity = "0";

            setTimeout(function () {

                alert.remove();

            }, 500);

        }, 5000);

    });


    // ====================================
    // DELETE PROJECT CONFIRMATION
    // ====================================

    const deleteForms = document.querySelectorAll(
        'form[action*="/projects/delete/"]'
    );

    deleteForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Are you sure you want to delete this project?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // ====================================
    // FORM RESET
    // ====================================

    const resetButtons = document.querySelectorAll(
        'button[type="reset"]'
    );

    resetButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            const form = button.closest("form");

            if (form) {

                setTimeout(function () {
                    form.reset();
                }, 0);

            }

        });

    });


    // ====================================
    // FORM INPUT VALIDATION
    // ====================================

    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const requiredFields = form.querySelectorAll("[required]");

            let valid = true;

            requiredFields.forEach(function (field) {

                if (!field.value.trim()) {

                    valid = false;
                    field.style.borderColor = "#e74c3c";

                } else {

                    field.style.borderColor = "";

                }

            });

            if (!valid) {

                event.preventDefault();

                alert("Please complete all required fields.");

            }

        });

    });


    // ====================================
    // EMAIL VALIDATION
    // ====================================

    const emailInput = document.getElementById("email");

    if (emailInput) {

        emailInput.addEventListener("input", function () {

            const emailPattern =
                /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            if (
                emailInput.value &&
                !emailPattern.test(emailInput.value)
            ) {

                emailInput.style.borderColor = "#e74c3c";

            } else {

                emailInput.style.borderColor = "";

            }

        });

    }


    // ====================================
    // CHARACTER COUNTER
    // ====================================

    const textareas = document.querySelectorAll(
        'textarea[maxlength]'
    );

    textareas.forEach(function (textarea) {

        textarea.addEventListener("input", function () {

            const maxLength = textarea.maxLength;

            const currentLength = textarea.value.length;

            textarea.setAttribute(
                "data-character-count",
                currentLength + "/" + maxLength
            );

        });

    });


    // ====================================
    // CURRENT YEAR
    // ====================================

    const yearElements = document.querySelectorAll(".current-year");

    yearElements.forEach(function (element) {

        element.textContent = new Date().getFullYear();

    });


    // ====================================
    // CONSOLE MESSAGE
    // ====================================

    console.log("Portfolio Builder loaded successfully.");

});
