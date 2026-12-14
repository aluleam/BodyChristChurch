
/* =========================================
   BODY OF CHRIST CHURCH
   Shared Form Handler
   ========================================= */

"use strict";

function initializeChurchForm({
    formId,
    buttonId,
    statusId,
    loadingText,
    successText
}) {

    const form = document.getElementById(formId);
    const button = document.getElementById(buttonId);
    const status = document.getElementById(statusId);

    if (!form || !button || !status) return;

    const originalButtonText = button.textContent.trim();

    let submitting = false;

    form.noValidate = false;


    /* =====================================
       1. STATUS MESSAGES
       ===================================== */

    function showStatus(message, type) {

        status.hidden = false;
        status.textContent = message;

        status.classList.remove(
            "is-loading",
            "is-success",
            "is-error"
        );

        status.classList.add(`is-${type}`);

    }


    /* =====================================
       2. PHONE VALIDATION
       ===================================== */

    const phone = form.querySelector('[name="phone"]');

    const originalPhoneRequired = phone?.required || false;

    function validatePhone() {

        if (!phone) return;

        const method = form.querySelector(
            '[name="contact_method"]:checked'
        );

        phone.required =
            originalPhoneRequired ||
            method?.value === "phone";

        const value = phone.value.trim();
        const digits = value.replace(/\D/g, "");

        const valid = !value || (
            /^[+\d\s().-]+$/.test(value) &&
            digits.length >= 7 &&
            digits.length <= 15
        );

        phone.setCustomValidity(
            valid ? "" : "Please enter a valid phone number."
        );

    }

    phone?.addEventListener("input", validatePhone);

    form.querySelectorAll(
        '[name="contact_method"]'
    ).forEach(input => {

        input.addEventListener("change", validatePhone);

    });

    validatePhone();


    /* =====================================
       3. LOADING STATE
       ===================================== */

    function setLoading(loading) {

        submitting = loading;
        button.disabled = loading;

        button.textContent = loading
            ? loadingText
            : originalButtonText;

        form.setAttribute(
            "aria-busy",
            String(loading)
        );

    }


    /* =====================================
       4. FORM SUBMISSION
       ===================================== */

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (submitting) return;

        validatePhone();

        if (!form.reportValidity()) return;

        const formData = new FormData(form);

        setLoading(true);

        showStatus(
            "Submitting your information...",
            "loading"
        );

        let successful = false;

        try {

            const response = await fetch(form.action, {

                method: "POST",

                body: formData,

                headers: {
                    "Accept": "application/json"
                }

            });

            const result = await response.json()
                .catch(() => null);


            /* SUCCESS */

            if (
                response.ok &&
                result &&
                result.ok !== false &&
                !result.errors &&
                !result.error
            ) {

                successful = true;

                showStatus(successText, "success");

                form.reset();

                window.location.assign("thank-you.html");

                return;

            }


            /* RATE LIMIT */

            if (response.status === 429) {

                showStatus(
                    "Too many submissions. Please try again later.",
                    "error"
                );

                return;

            }


            /* SERVER VALIDATION ERRORS */

            if (Array.isArray(result?.errors)) {

                const message = result.errors
                    .map(error => error.message)
                    .filter(Boolean)
                    .join(" ");

                showStatus(
                    message || "Please review your information.",
                    "error"
                );

            } else {

                showStatus(
                    "We could not confirm your submission. Please contact the church if the problem continues.",
                    "error"
                );

            }

        } catch (error) {

            showStatus(
                "We could not confirm your submission. Please check your connection before trying again.",
                "error"
            );

        } finally {

            if (!successful) {
                setLoading(false);
            }

        }

    });

}
