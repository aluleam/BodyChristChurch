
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

        loadingText: "Submitting Application...",

        successText:
            "Thank you! Your membership application has been received."

    });

});
