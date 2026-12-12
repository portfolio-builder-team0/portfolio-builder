// ========================================
// PORTFOLIO BUILDER - MAIN JAVASCRIPT
// Small helpers for a nicer experience.
// All real checks happen on the server (validation.py, business_logic.py).
// ========================================

document.addEventListener("DOMContentLoaded", function () {

    // ---------- Mobile navigation ----------

    const menuToggle = document.getElementById("menuToggle");
    const navMenu = document.getElementById("navMenu");

    function setMenuOpen(isOpen) {
        navMenu.classList.toggle("show", isOpen);
        menuToggle.setAttribute("aria-expanded", String(isOpen));
        const icon = menuToggle.querySelector("i");
        if (icon) {
            icon.classList.toggle("fa-bars", !isOpen);
            icon.classList.toggle("fa-times", isOpen);
        }
    }

    if (menuToggle && navMenu) {
        menuToggle.addEventListener("click", function () {
            setMenuOpen(!navMenu.classList.contains("show"));
        });

        navMenu.querySelectorAll("a").forEach(function (link) {
            link.addEventListener("click", function () {
                setMenuOpen(false);
            });
        });
    }


    // ---------- Flash messages ----------
    // Every message can be closed; success messages also fade out by themselves.

    document.querySelectorAll(".alert").forEach(function (alert) {
        const closeButton = alert.querySelector(".close-alert");
        if (closeButton) {
            closeButton.addEventListener("click", function () {
                alert.remove();
            });
        }

        if (alert.classList.contains("alert-success")) {
            setTimeout(function () {
                alert.style.transition = "opacity 0.5s ease";
                alert.style.opacity = "0";
                setTimeout(function () { alert.remove(); }, 500);
            }, 5000);
        }
    });


    // ---------- Confirm destructive actions ----------
    // Any form with data-confirm asks before it is submitted (delete, unpublish).

    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!window.confirm(form.dataset.confirm)) {
                event.preventDefault();
            }
        });
    });


    // ---------- Character counters ----------

    document.querySelectorAll(".char-counter[data-for]").forEach(function (counter) {
        const field = document.getElementById(counter.dataset.for);
        if (!field || !field.maxLength || field.maxLength < 0) {
            return;
        }

        function update() {
            const used = field.value.length;
            counter.textContent = used + " / " + field.maxLength + " characters";
            counter.classList.toggle("near-limit", used > field.maxLength * 0.9);
        }

        field.addEventListener("input", update);
        update();
    });


    // ---------- Copy the public link ----------

    document.querySelectorAll("[data-copy-target]").forEach(function (button) {
        button.addEventListener("click", function () {
            const input = document.getElementById(button.dataset.copyTarget);
            if (!input) {
                return;
            }

            input.select();
            const done = function () {
                button.innerHTML = '<i class="fas fa-check"></i> Copied';
            };

            if (navigator.clipboard && window.isSecureContext) {
                navigator.clipboard.writeText(input.value).then(done);
            } else {
                document.execCommand("copy");
                done();
            }
        });
    });


    // ---------- Current year in the footer ----------

    document.querySelectorAll(".current-year").forEach(function (element) {
        element.textContent = new Date().getFullYear();
    });

});
