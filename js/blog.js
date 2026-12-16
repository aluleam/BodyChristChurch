/* =========================================
   BODY OF CHRIST CHURCH
   Interactive Church Blog
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {

    function t(key, fallback, values = {}) {
        const text = window.churchI18n?.t("library_ui." + key, fallback) ?? fallback;
        return text.replace(/\{(\w+)\}/g, (match, name) =>
            Object.hasOwn(values, name) ? String(values[name]) : match
        );
    }


    const controls = document.getElementById("blog-controls");
    const searchInput = document.getElementById("search-input");
    const featured = document.getElementById("featured");
    const noResults = document.getElementById("no-results");

    const posts = Array.from(
        document.querySelectorAll(".blog-post[data-category]")
    );

    if (!controls || !searchInput || !posts.length) return;

    const searchForm = searchInput.closest("form");

    let selectedCategory = "all";


    /* =====================================
       1. ENABLE SEARCH
       ===================================== */

    searchInput.disabled = false;

    searchForm?.querySelectorAll("button").forEach(button => {
        button.disabled = false;
    });


    /* =====================================
       2. NORMALIZE SEARCH TEXT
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
       3. GENERATE CATEGORY FILTERS
       ===================================== */

    const categories = [
        "all",
        ...new Set(
            posts.map(post => post.dataset.category)
        )
    ];

    const filters = document.createElement("div");

    filters.className = "blog-filter-controls";

    filters.setAttribute("role", "group");

    filters.setAttribute(
        "aria-label",
        t("blog_filter_label", "Filter articles by category")
    );

    function categoryLabel(category) {
        const fallback = category === "all" ? "All Articles" :
            category.replace(/-/g, " ").replace(/\b\w/g, letter => letter.toUpperCase());
        return t("blog_category_" + category, fallback);
    }

    categories.forEach(category => {

        const button = document.createElement("button");

        button.type = "button";

        button.className = "filter-button";

        button.dataset.filter = category;

        button.textContent = categoryLabel(category);

        button.addEventListener("click", () => {

            selectedCategory = category;

            filterPosts();

        });

        filters.appendChild(button);

    });

    searchForm?.after(filters);

    if (!searchForm) {
        controls.appendChild(filters);
    }


    /* =====================================
       4. RESULTS STATUS
       ===================================== */

    const status = document.createElement("p");

    status.className = "blog-results-status";

    status.setAttribute("role", "status");

    status.setAttribute("aria-live", "polite");

    filters.after(status);


    /* =====================================
       5. SEARCH AND FILTER ARTICLES
       ===================================== */

    function filterPosts() {

        const query = normalize(searchInput.value);

        const words = query.split(" ").filter(Boolean);

        let visibleCount = 0;

        posts.forEach(post => {

            const category = post.dataset.category;

            const content = normalize([

                post.textContent,
                post.dataset.tags,
                category

            ].join(" "));

            const matchesCategory =

                selectedCategory === "all" ||
                category === selectedCategory;

            const matchesSearch = words.every(word =>

                content.includes(word)

            );

            const visible =
                matchesCategory && matchesSearch;

            post.hidden = !visible;

            if (visible) {
                visibleCount++;
            }

        });


        /* FEATURED ARTICLE */

        if (featured) {

            featured.hidden = !posts.some(post =>

                featured.contains(post) && !post.hidden

            );

        }


        /* UPDATE CATEGORY BUTTONS */

        filters.querySelectorAll("[data-filter]")
            .forEach(button => {

                const active =
                    button.dataset.filter === selectedCategory;

                button.classList.toggle("active", active);

                button.setAttribute(
                    "aria-pressed",
                    String(active)
                );

            });


        /* UPDATE RESULTS */

        status.textContent =
            t("blog_count", "Showing {count} of {total} articles.", {count: visibleCount, total: posts.length});

        if (noResults) {

            noResults.hidden = visibleCount !== 0;

        }

    }


    /* =====================================
       6. SEARCH EVENTS
       ===================================== */

    searchInput.addEventListener("input", filterPosts);

    searchForm?.addEventListener("submit", event => {

        event.preventDefault();

        filterPosts();

    });


    /* =====================================
       7. RESET SEARCH
       ===================================== */

    const resetButton = document.createElement("button");

    resetButton.type = "button";

    resetButton.className = "btn btn-secondary";

    resetButton.textContent = t("reset_filters", "Reset Filters");

    resetButton.addEventListener("click", () => {

        searchInput.value = "";

        selectedCategory = "all";

        filterPosts();

        searchInput.focus();

    });

    filters.appendChild(resetButton);


    /* =====================================
       8. SUPPORT DIRECT ARTICLE LINKS
       ===================================== */

    function revealLinkedArticle() {

        const id = window.location.hash.slice(1);

        if (!id) return;

        const post = posts.find(article => article.id === id);

        if (!post) return;

        if (post.hidden) {

            searchInput.value = "";

            selectedCategory = "all";

            filterPosts();

        }

        post.scrollIntoView({
            block: "start"
        });

    }

    window.addEventListener(
        "hashchange",
        revealLinkedArticle
    );


    /* =====================================
       9. INITIALIZE
       ===================================== */

    filterPosts();

    revealLinkedArticle();

    document.addEventListener("church-language-changed", () => {
        filters.setAttribute("aria-label", t("blog_filter_label", "Filter articles by category"));
        filters.querySelectorAll("[data-filter]").forEach(button => {
            button.textContent = categoryLabel(button.dataset.filter);
        });
        resetButton.textContent = t("reset_filters", "Reset Filters");
        filterPosts();
    });

});
