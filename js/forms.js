/* =========================================
   BODY OF CHRIST CHURCH
   Multilingual Shared Form Handler
   ========================================= */

"use strict";

function initializeChurchForm({
    formId,
    buttonId,
    statusId,
    loadingText,
    successText,
    loadingKey,
    successKey
}) {

    const form = document.getElementById(formId);
    const button = document.getElementById(buttonId);
    const status = document.getElementById(statusId);

    if (!form || !button || !status) return;

    const originalButtonText = button.textContent.trim();
    const originalButtonKey = button.dataset.i18n;

    let submitting = false;
    let currentStatus = null;

    form.noValidate = false;

    function t(key, fallback) {
        return window.churchI18n?.t(key, fallback) ?? fallback;
    }


    /* =====================================
       1. STATUS MESSAGES
       ===================================== */

    function showStatus(key, fallback, type) {

        currentStatus = { key, fallback, type };

        status.hidden = false;
        status.textContent = t(key, fallback);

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
            valid ? "" : t(
                "forms.invalid_phone",
                "Please enter a valid phone number."
            )
        );
    }


    /* =====================================
       3. FIELD VALIDATION
       ===================================== */

    function validateField(field) {

        if (!field.willValidate) return;

        field.setCustomValidity("");

        if (field === phone) {
            validatePhone();

            if (field.validity.customError) return;
        }

        if (field.validity.valueMissing) {

            field.setCustomValidity(t(
                "forms.required",
                "Please complete this required field."
            ));

        } else if (
            field.type === "email" &&
            field.validity.typeMismatch
        ) {

            field.setCustomValidity(t(
                "forms.invalid_email",
                "Please enter a valid email address."
            ));

        } else if (!field.validity.valid) {

            field.setCustomValidity(t(
                "forms.invalid_field",
                "Please check this field."
            ));

        }
    }

    function validateAllFields() {

        Array.from(form.elements).forEach(field => {
            if (field.willValidate) {
                validateField(field);
            }
        });
    }

    form.addEventListener("input", event => {
        validateField(event.target);
    });

    form.addEventListener("change", event => {

        validateField(event.target);

        if (event.target.name === "contact_method") {
            if (phone) validateField(phone);
        }
    });

    form.addEventListener("invalid", event => {
        validateField(event.target);
    }, true);

    validatePhone();


    /* =====================================
       4. LOADING STATE
       ===================================== */

    function updateButton() {

        button.textContent = submitting
            ? t(
                loadingKey || "forms.submitting",
                loadingText
            )
            : originalButtonKey
                ? t(originalButtonKey, originalButtonText)
                : originalButtonText;
    }

    function setLoading(loading) {

        submitting = loading;
        button.disabled = loading;

        updateButton();

        form.setAttribute(
            "aria-busy",
            String(loading)
        );
    }


    /* =====================================
       5. LANGUAGE CHANGES
       ===================================== */

    document.addEventListener(
        "church-language-changed",
        () => {

            updateButton();
            validateAllFields();

            if (currentStatus) {

                const { key, fallback, type } = currentStatus;

                showStatus(key, fallback, type);
            }
        }
    );


    /* =====================================
       6. FORM SUBMISSION
       ===================================== */

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (submitting) return;

        validateAllFields();

        if (!form.reportValidity()) return;

        const formData = new FormData(form);

        setLoading(true);

        showStatus(
            "forms.submitting",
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

                showStatus(
                    successKey || "forms.success",
                    successText,
                    "success"
                );

                form.reset();

                window.location.assign("thank-you.html");

                return;
            }


            /* RATE LIMIT */

            if (response.status === 429) {

                showStatus(
                    "forms.rate_limit",
                    "Too many submissions. Please try again later.",
                    "error"
                );

                return;
            }


            /* SERVER VALIDATION ERRORS */

            if (Array.isArray(result?.errors)) {

                console.warn(
                    "Form validation failed."
                );

                showStatus(
                    "forms.review_information",
                    "Please review your information.",
                    "error"
                );

            } else {

                showStatus(
                    "forms.submission_error",
                    "We could not confirm your submission. Please contact the church if the problem continues.",
                    "error"
                );
            }

        } catch (error) {

            showStatus(
                "forms.connection_error",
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
