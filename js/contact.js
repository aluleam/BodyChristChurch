/* =========================================
   BODY OF CHRIST CHURCH
   Contact Form
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    initializeChurchForm({

        formId: "church-contact-form",

        buttonId: "submit-button",

        statusId: "form-status",

        loadingKey: "forms.contact_loading",
        successKey: "forms.contact_success",

        loadingText: "Sending Message...",

        successText:
            "Thank you! Your message has been sent successfully."

    });

});
