/* =========================================
   BODY OF CHRIST CHURCH
   Resource Library
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    function t(key, fallback, values = {}) {
        const text = window.churchI18n?.t("library_ui." + key, fallback) ?? fallback;
        return text.replace(/\{(\w+)\}/g, (match, name) =>
            Object.hasOwn(values, name) ? String(values[name]) : match
        );
    }


    const grid = document.getElementById("resource-grid");

    const searchForm = document.getElementById(
        "resource-search-form"
    );

    const searchInput = document.getElementById(
        "search-input"
    );

    const filters = document.getElementById(
        "resource-filters"
    );

    const status = document.getElementById(
        "resource-results-status"
    );

    const emptyState = document.getElementById(
        "resource-empty-state"
    );

    const resetButton = document.getElementById(
        "reset-resource-filters"
    );

    if (!grid || !searchForm || !searchInput || !filters) return;

    const filterButtons = filters.querySelectorAll(
        "[data-filter]"
    );

    let selectedCategory = "all";


    /* =====================================
       1. SEARCH NORMALIZATION
       ===================================== */

    function normalize(value) {

        return String(value || "")
            .toLowerCase()
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .replace(/\s+/g, " ")
            .trim();

    }


    /* =====================================
       2. SEARCH AND FILTER RESOURCES
       ===================================== */

    function filterResources() {

        const cards = Array.from(
            grid.querySelectorAll(".resource-card")
        );

        const query = normalize(searchInput.value);

        const words = query.split(" ").filter(Boolean);

        let visibleCount = 0;

        cards.forEach(card => {

            const category = card.dataset.category || "";

            const searchableContent = normalize([

                card.textContent,
                card.dataset.keywords,
                category.replace(/-/g, " ")

            ].join(" "));

            const matchesCategory =

                selectedCategory === "all" ||
                category === selectedCategory;

            const matchesSearch = words.every(word =>

                searchableContent.includes(word)

            );

            const visible =
                matchesCategory && matchesSearch;

            card.hidden = !visible;

            if (visible) {
                visibleCount++;
            }

        });


        /* UPDATE RESULTS COUNT */

        if (status) {

            status.hidden = false;

            status.textContent =

                t("resource_count", "Showing {count} of {total} resources.", {count: visibleCount, total: cards.length});

        }


        /* EMPTY SEARCH RESULTS */

        if (emptyState) {

            emptyState.hidden = visibleCount !== 0;

        }


        /* UPDATE FILTER BUTTONS */

        filterButtons.forEach(button => {

            const active =

                button.dataset.filter === selectedCategory;

            button.classList.toggle("active", active);

            button.setAttribute(
                "aria-pressed",
                String(active)
            );

        });

    }


    /* =====================================
       3. SEARCH EVENTS
       ===================================== */

    searchInput.addEventListener(
        "input",
        filterResources
    );

    searchForm.addEventListener("submit", event => {

        event.preventDefault();

        filterResources();

    });


    /* =====================================
       4. CATEGORY FILTERS
       ===================================== */

    filterButtons.forEach(button => {

        button.addEventListener("click", () => {

            selectedCategory = button.dataset.filter;

            filterResources();

        });

    });


    /* =====================================
       5. RESET SEARCH AND FILTERS
       ===================================== */

    function resetResources() {

        searchInput.value = "";

        selectedCategory = "all";

        filterResources();

    }

    searchForm.addEventListener("reset", event => {

        event.preventDefault();

        resetResources();

        searchInput.focus();

    });

    resetButton?.addEventListener("click", () => {

        resetResources();

        searchInput.focus();

    });


    /* =====================================
       6. INITIALIZE RESOURCE LIBRARY
       ===================================== */

    searchForm.hidden = false;

    filters.hidden = false;

    filterResources();

    document.addEventListener("church-language-changed", filterResources);

});
