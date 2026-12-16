/* =========================================
   BODY OF CHRIST CHURCH
   Membership Application
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    initializeChurchForm({

        formId: "membership-form",

        buttonId: "submit-membership",

        statusId: "membership-form-status",

        loadingKey: "forms.membership_loading",

        successKey: "forms.membership_success",

        loadingText: "Submitting Application...",

        successText:
            "Thank you! Your membership application has been received."

    });

});
