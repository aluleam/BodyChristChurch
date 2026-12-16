/* =========================================
   BODY OF CHRIST CHURCH
   Shared Website Functionality
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    initializeBackToTop();
    initializeExternalLinks();
    initializeCopyright();

});


/* =========================================
   1. BACK TO TOP BUTTON
   ========================================= */

function initializeBackToTop() {

    if (document.querySelector(
        ".site-back-to-top, .back-to-top, #back-to-top"
    )) return;

    const button = document.createElement("button");

    button.type = "button";
    button.className = "site-back-to-top";
    button.textContent = "↑";
    button.hidden = true;

    button.setAttribute(
        "aria-label",
        "Back to top"
    );

    button.dataset.i18nAriaLabel = "shared_ui.back_to_top";
    document.body.appendChild(button);

    function updateVisibility() {

        button.hidden = window.scrollY < 600;

    }

    window.addEventListener(
        "scroll",
        updateVisibility,
        { passive: true }
    );

    button.addEventListener("click", () => {

        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        const brand = document.querySelector(".church-brand");

        if (brand) {
            brand.focus({ preventScroll: true });
        }

        window.scrollTo({
            top: 0,
            behavior: reducedMotion ? "instant" : "smooth"
        });

    });

    updateVisibility();

}


/* =========================================
   2. EXTERNAL LINK SAFETY
   ========================================= */

function initializeExternalLinks() {

    const links = document.querySelectorAll(
        'a[target="_blank"]'
    );

    links.forEach(link => {

        link.relList.add("noopener");

    });

}


/* =========================================
   3. AUTOMATIC COPYRIGHT YEAR
   ========================================= */

function initializeCopyright() {

    const year = new Date().getFullYear();

    document.querySelectorAll(
        "[data-current-year]"
    ).forEach(element => {

        element.textContent = year;

    });

}
