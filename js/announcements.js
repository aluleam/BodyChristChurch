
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

        return category.replace(/-/g, " ")
            .replace(/\b\w/g, letter => letter.toUpperCase());

    }

    function formatDate(date) {

        return new Intl.DateTimeFormat("en-US", {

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
                ? "Important Update"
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
            announcement.title
        );

        const description = createElement(
            "p",
            "announcement-description",
            announcement.description
        );

        card.append(header, title, description);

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

    function initializeFilters(container, label, before) {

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

        controls.setAttribute("aria-label", label);

        const status = createElement(
            "p",
            "announcement-results-status"
        );

        status.setAttribute("aria-live", "polite");


        function filterAnnouncements(category) {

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
                `Showing ${visibleCount} of ${cards.length} announcements.`;

        }


        categories.forEach(category => {

            const button = createElement(
                "button",
                "filter-button",
                category === "all"
                    ? "All Announcements"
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
                content || firstCard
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
            announcementsList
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

        announcementsList.appendChild(

            createElement(
                "p",
                "announcement-load-error",
                "Church updates are temporarily unavailable. Please check back later."
            )

        );

    }

});
