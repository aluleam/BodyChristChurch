/* =========================================
   BODY OF CHRIST CHURCH
   Church Announcements and Updates
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", async () => {

    const announcementsList = document.getElementById(
        "announcements-list"
    );

    const alertsContainer = document.getElementById(
        "alerts-container"
    );

    const noAnnouncements = document.getElementById(
        "no-announcements"
    );

    const noAlerts = document.getElementById(
        "no-alerts"
    );

    const archive = document.getElementById("archive");

    if (!announcementsList || !alertsContainer) return;

    // Multilingual UI: keep data identifiers and time calculations unchanged.
    const language = () => window.churchI18n?.language || "en";
    const locale = () => ({en: "en-US", fr: "fr-FR", sw: "sw-KE"}[language()] || "en-US");
    const t = (key, fallback) => window.churchI18n?.t(`media_ui.${key}`, fallback) ?? fallback;
    const localized = (record, field) => record.translations?.[language()]?.[field] ?? record[field] ?? "";
    const fill = (text, values) => text.replace(/\{(\w+)\}/g, (match, key) => values[key] ?? match);



    /* =====================================
       1. HELPER FUNCTIONS
       ===================================== */

    function createElement(tag, className, text) {

        const element = document.createElement(tag);

        if (className) {
            element.className = className;
        }

        if (text !== undefined) {
            element.textContent = text;
        }

        return element;

    }

    function formatCategory(category) {

        return t(`category_${category}`, category.replace(/-/g, " ").replace(/\b\w/g, letter => letter.toUpperCase()));

    }

    function formatDate(date) {

        return new Intl.DateTimeFormat(locale(), {

            month: "long",
            day: "numeric",
            year: "numeric",
            timeZone: "UTC"

        }).format(new Date(`${date}T00:00:00Z`));

    }


    /* =====================================
       2. CREATE ANNOUNCEMENT CARD
       ===================================== */

    function createAnnouncement(announcement) {

        const card = createElement(
            "article",
            "announcement-card"
        );

        card.dataset.category = announcement.category;
        card.dataset.date = announcement.date;
        card.dataset.status = "active";

        const header = createElement(
            "div",
            "announcement-header"
        );

        const badge = createElement(
            "span",
            "announcement-badge",
            announcement.important
                ? t("important_update", "Important Update")
                : formatCategory(announcement.category)
        );

        const date = createElement(
            "time",
            "announcement-date",
            formatDate(announcement.date)
        );

        date.dateTime = announcement.date;

        header.append(badge, date);

        const title = createElement(
            "h3",
            "announcement-title",
            localized(announcement, "title")
        );

        const description = createElement(
            "p",
            "announcement-description",
            localized(announcement, "description")
        );

        card.append(header, title, description);
        document.addEventListener("church-language-changed", () => {
            badge.textContent = announcement.important ? t("important_update", "Important Update") : formatCategory(announcement.category);
            date.textContent = formatDate(announcement.date);
            title.textContent = localized(announcement, "title");
            description.textContent = localized(announcement, "description");
        });

        if (announcement.important) {

            card.classList.add(
                "announcement-important"
            );

        }

        return card;

    }


    /* =====================================
       3. CATEGORY FILTERING
       ===================================== */

    function initializeFilters(container, label, before, labelKey) {

        const cards = Array.from(

            container.querySelectorAll(
                ".announcement-card[data-category]"
            )

        );

        if (!cards.length) return;

        const categories = [
            "all",
            ...new Set(
                cards.map(card => card.dataset.category)
            )
        ];

        const controls = createElement(
            "div",
            "announcement-filter-controls"
        );

        controls.setAttribute("role", "group");

        controls.setAttribute("aria-label", t(labelKey, label));
        let activeCategory = "all";

        const status = createElement(
            "p",
            "announcement-results-status"
        );

        status.setAttribute("aria-live", "polite");


        function filterAnnouncements(category) {
            activeCategory = category;

            let visibleCount = 0;

            cards.forEach(card => {

                const visible =

                    category === "all" ||
                    card.dataset.category === category;

                card.hidden = !visible;

                if (visible) {
                    visibleCount++;
                }

            });

            controls.querySelectorAll("button")
                .forEach(button => {

                    const active =
                        button.dataset.filter === category;

                    button.classList.toggle(
                        "active",
                        active
                    );

                    button.setAttribute(
                        "aria-pressed",
                        String(active)
                    );

                });

            status.textContent =
                fill(t("filter_count", "Showing {visible} of {total} announcements."), {visible: visibleCount, total: cards.length});

        }


        categories.forEach(category => {

            const button = createElement(
                "button",
                "filter-button",
                category === "all"
                    ? t("all_announcements", "All Announcements")
                    : formatCategory(category)
            );

            button.type = "button";

            button.dataset.filter = category;

            button.addEventListener("click", () => {

                filterAnnouncements(category);

            });

            controls.appendChild(button);

        });

        before.before(controls, status);

        filterAnnouncements("all");
        document.addEventListener("church-language-changed", () => {
            controls.setAttribute("aria-label", t(labelKey, label));
            controls.querySelectorAll("button").forEach(button => {
                button.textContent = button.dataset.filter === "all" ? t("all_announcements", "All Announcements") : formatCategory(button.dataset.filter);
            });
            filterAnnouncements(activeCategory);
        });

    }


    /* =====================================
       4. ARCHIVED ANNOUNCEMENTS
       ===================================== */

    if (archive) {

        const firstCard = archive.querySelector(
            ".announcement-card"
        );

        if (firstCard) {

            const content = archive.querySelector(
                ".archive-container"
            );

            initializeFilters(
                archive,
                "Filter archived announcements",
                content || firstCard,
                "filter_archive"
            );

        }

    }


    /* =====================================
       5. LOAD CURRENT ANNOUNCEMENTS
       ===================================== */

    try {

        const response = await fetch(
            "../data/announcements.json"
        );

        if (!response.ok) {

            throw new Error(`HTTP ${response.status}`);

        }

        const data = await response.json();

        if (!Array.isArray(data.announcements)) {

            throw new Error("Invalid announcement data");

        }

        const announcements = data.announcements
            .filter(announcement =>

                announcement &&
                typeof announcement.title === "string" &&
                typeof announcement.description === "string" &&
                typeof announcement.category === "string" &&
                typeof announcement.date === "string" &&
                /^\d{4}-\d{2}-\d{2}$/.test(announcement.date) &&
                !Number.isNaN(Date.parse(announcement.date))

            )
            .sort((a, b) =>

                b.date.localeCompare(a.date)

            );


        /* =================================
           6. DISPLAY ANNOUNCEMENTS
           ================================= */

        announcements.forEach(announcement => {

            const card = createAnnouncement(
                announcement
            );

            if (announcement.important === true) {

                alertsContainer.appendChild(card);

            } else {

                announcementsList.appendChild(card);

            }

        });

        if (noAlerts) {

            noAlerts.hidden = Boolean(
                alertsContainer.querySelector(
                    ".announcement-card"
                )
            );

        }

        if (noAnnouncements) {

            noAnnouncements.hidden = Boolean(
                announcementsList.querySelector(
                    ".announcement-card"
                )
            );

        }

        initializeFilters(
            announcementsList,
            "Filter current announcements",
            announcementsList,
            "filter_current"
        );

    } catch (error) {

        console.error(
            "Could not load church announcements:",
            error
        );

        if (noAnnouncements) {
            noAnnouncements.hidden = true;
        }

        if (noAlerts) {
            noAlerts.hidden = true;
        }

        const loadError = createElement(
                "p",
                "announcement-load-error",
                t("announcement_error", "Church updates are temporarily unavailable. Please check back later.")
            );
        announcementsList.appendChild(loadError);
        document.addEventListener("church-language-changed", () => { loadError.textContent = t("announcement_error", "Church updates are temporarily unavailable. Please check back later."); });

    }

});
