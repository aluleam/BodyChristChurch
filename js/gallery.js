/* =========================================
   BODY OF CHRIST CHURCH
   Interactive Photo Gallery
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    function t(key, fallback, values = {}) {
        const text = window.churchI18n?.t("library_ui." + key, fallback) ?? fallback;
        return text.replace(/\{(\w+)\}/g, (match, name) =>
            Object.hasOwn(values, name) ? String(values[name]) : match
        );
    }


    const grid = document.getElementById("gallery-grid");

    if (!grid) return;

    const items = Array.from(
        grid.querySelectorAll(".gallery-item")
    );

    const filters = document.getElementById("gallery-filters");

    const filterButtons = document.querySelectorAll(
        "#gallery-filters [data-filter]"
    );

    const emptyState = document.querySelector(
        ".gallery-empty-state"
    );

    const status = document.querySelector(".gallery-status");

    const resetButton = document.getElementById(
        "reset-gallery-filter"
    );

    let visibleItems = [...items];
    let currentIndex = 0;
    let selectedCategory = "all";


    /* =====================================
       1. GALLERY FILTERING
       ===================================== */

    function filterGallery(category) {
        selectedCategory = category;

        visibleItems = [];

        items.forEach(item => {

            const matches =
                category === "all" ||
                item.dataset.category === category;

            item.hidden = !matches;

            if (matches) {
                visibleItems.push(item);
            }

        });

        filterButtons.forEach(button => {

            const active = button.dataset.filter === category;

            button.classList.toggle("active", active);

            button.setAttribute(
                "aria-pressed",
                String(active)
            );

        });

        if (emptyState) {
            emptyState.hidden = visibleItems.length !== 0;
        }

        if (status) {

            const count = visibleItems.length;

            status.hidden = false;

            status.textContent =
                t("gallery_count", "Showing {count} of {total} photographs.", {count, total: items.length});

        }

    }

    filterButtons.forEach(button => {

        button.addEventListener("click", () => {

            filterGallery(button.dataset.filter);

        });

    });

    resetButton?.addEventListener("click", () => {

        filterGallery("all");

        filters?.querySelector('[data-filter="all"]')?.focus();

    });

    if (filters) {
        filters.hidden = false;
    }

    filterGallery("all");
    document.addEventListener("church-language-changed", () => filterGallery(selectedCategory));


    /* =====================================
       2. PHOTO VIEWER
       ===================================== */

    const dialog = document.getElementById("gallery-lightbox");

    const viewerImage = document.getElementById("lightbox-image");

    const caption = document.getElementById("lightbox-caption");

    const counter = document.getElementById("lightbox-counter");

    const previousButton = document.getElementById(
        "lightbox-previous"
    );

    const nextButton = document.getElementById(
        "lightbox-next"
    );

    if (
        !dialog ||
        !viewerImage ||
        !caption ||
        !counter ||
        !previousButton ||
        !nextButton ||
        typeof dialog.showModal !== "function"
    ) return;


    /* =====================================
       3. DISPLAY PHOTOGRAPH
       ===================================== */

    function showPhoto(index) {

        if (!visibleItems.length) return;

        currentIndex = (
            index + visibleItems.length
        ) % visibleItems.length;

        const item = visibleItems[currentIndex];

        const image = item.querySelector("img");

        const link = item.querySelector(
            ".gallery-image-link"
        );

        const title = item.querySelector(
            ".gallery-caption h3"
        );

        const description = item.querySelector(
            ".gallery-caption p"
        );

        const credit = item.querySelector(
            ".gallery-caption small"
        );

        if (!image) return;

        viewerImage.src = link?.href || image.src;
        viewerImage.alt = image.alt;
        viewerImage.hidden = false;

        caption.textContent = [
            title?.textContent.trim(),
            description?.textContent.trim(),
            credit?.textContent.trim()
        ].filter(Boolean).join(" — ");

        counter.textContent =
            `${currentIndex + 1} / ${visibleItems.length}`;

        previousButton.disabled = visibleItems.length < 2;
        nextButton.disabled = visibleItems.length < 2;

    }


    /* =====================================
       4. OPEN PHOTO VIEWER
       ===================================== */

    let lastFocusedElement = null;

    items.forEach(item => {

        const link = item.querySelector(
            ".gallery-image-link"
        );

        if (!link) return;

        link.addEventListener("click", event => {

            if (
                event.ctrlKey ||
                event.metaKey ||
                event.shiftKey ||
                event.altKey
            ) return;

            const index = visibleItems.indexOf(item);

            if (index === -1) return;

            event.preventDefault();

            lastFocusedElement = link;

            showPhoto(index);

            if (!dialog.open) {
                dialog.showModal();
            }

            document.body.classList.add("lightbox-open");

        });

    });


    /* =====================================
       5. PREVIOUS AND NEXT
       ===================================== */

    previousButton.addEventListener("click", () => {

        showPhoto(currentIndex - 1);

    });

    nextButton.addEventListener("click", () => {

        showPhoto(currentIndex + 1);

    });


    /* =====================================
       6. KEYBOARD NAVIGATION
       ===================================== */

    dialog.addEventListener("keydown", event => {

        if (event.key === "ArrowLeft") {

            event.preventDefault();

            showPhoto(currentIndex - 1);

        }

        if (event.key === "ArrowRight") {

            event.preventDefault();

            showPhoto(currentIndex + 1);

        }

    });


    /* =====================================
       7. CLOSE PHOTO VIEWER
       ===================================== */

    dialog.addEventListener("click", event => {

        if (event.target === dialog) {

            dialog.close();

        }

    });

    dialog.addEventListener("close", () => {

        document.body.classList.remove("lightbox-open");

        viewerImage.hidden = true;

        viewerImage.removeAttribute("src");

        lastFocusedElement?.focus();

    });

    document.addEventListener("church-language-changed", () => {
        if (dialog.open) showPhoto(currentIndex);
    });

});
