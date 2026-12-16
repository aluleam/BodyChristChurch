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

    // Automatic expiration: compare wall-clock times in the church timezone.
    function churchNow(timezone, instant = new Date()) {
        const parts = Object.fromEntries(new Intl.DateTimeFormat("en-US", {
            timeZone: timezone, year: "numeric", month: "2-digit", day: "2-digit",
            hour: "2-digit", minute: "2-digit", hourCycle: "h23"
        }).formatToParts(instant).map(part => [part.type, part.value]));
        return `${parts.year}-${parts.month}-${parts.day}T${parts.hour}:${parts.minute}`;
    }

    function validDeadline(value) {
        if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}T(?:[01]\d|2[0-3]):[0-5]\d$/.test(value)) return false;
        const date = new Date(`${value}:00Z`);
        return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 16) === value;
    }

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
            badge.textContent = announcement.important && card.dataset.status !== "archived" ? t("important_update", "Important Update") : formatCategory(announcement.category);
            const archivedLabel = card.querySelector(".auto-archive-footer .announcement-status");
            if (archivedLabel) archivedLabel.textContent = t("expiration_archived", "Archived");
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

    function initializeFilters(container, label, before, labelKey, initialCategory = "all") {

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

        filterAnnouncements(categories.includes(initialCategory) ? initialCategory : "all");
        const updateLanguage = () => {
            controls.setAttribute("aria-label", t(labelKey, label));
            controls.querySelectorAll("button").forEach(button => {
                button.textContent = button.dataset.filter === "all" ? t("all_announcements", "All Announcements") : formatCategory(button.dataset.filter);
            });
            filterAnnouncements(activeCategory);
        };
        document.addEventListener("church-language-changed", updateLanguage);
        return () => {
            document.removeEventListener("church-language-changed", updateLanguage);
            controls.remove();
            status.remove();
            cards.forEach(card => { card.hidden = false; });
            return activeCategory;
        };

    }


    /* =====================================
       4. ARCHIVED ANNOUNCEMENTS
       ===================================== */

    /* =====================================
       5. LOAD CURRENT ANNOUNCEMENTS
       ===================================== */

    try {

        const response = await fetch(
            "../data/announcements.json", { cache: "no-store" }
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

        // Linked announcements expire with the special event, unless an explicit
        // expiresAt overrides it. Missing or invalid deadlines stay active.
        let eventConfig = null;
        if (announcements.some(item => item.eventId && !item.expiresAt)) {
            try {
                const response = await fetch("../data/events.json", { cache: "no-store" });
                if (!response.ok) throw new Error(`HTTP ${response.status}`);
                eventConfig = await response.json();
            } catch (error) {
                console.warn("Unable to load linked event deadlines:", error);
            }
        }
        const timezone = eventConfig?.timezone || "America/Chicago";

        function deadline(item) {
            if (item.expiresAt != null) return validDeadline(item.expiresAt) ? item.expiresAt : null;
            const event = eventConfig?.specialEvents?.find(event => event.id === item.eventId);
            const value = event && `${event.date}T${event.endTime}`;
            return validDeadline(value) ? value : null;
        }

        const archiveContainer = archive?.querySelector(".archive-container");
        const records = announcements.map(item => ({
            item, card: createAnnouncement(item), expiresAt: deadline(item), state: null
        }));
        let cleanCurrent = null;
        let cleanArchive = null;

        function archiveDestination(year) {
            const groups = Array.from(archiveContainer.querySelectorAll(":scope > details"));
            const groupYear = group => group.dataset.autoYear || group.querySelector(".announcement-card[data-date]")?.dataset.date?.slice(0, 4);
            let group = groups.find(group => groupYear(group) === year);
            if (!group) {
                group = createElement("details", "archive-year");
                group.dataset.autoYear = year;
                const summary = createElement("summary", "", fill(t("expiration_year", "{year} Announcements"), {year}));
                group.append(summary, createElement("div", "archive-content"));
                const next = groups.find(group => groupYear(group) && groupYear(group) < year);
                archiveContainer.insertBefore(group, next || null);
                document.addEventListener("church-language-changed", () => {
                    summary.textContent = fill(t("expiration_year", "{year} Announcements"), {year});
                });
            }
            return group.querySelector(".archive-content") || group;
        }

        function refreshAnnouncements() {
            const now = churchNow(timezone);
            let changed = false;
            records.forEach(record => {
                const expired = Boolean(record.expiresAt && record.expiresAt <= now);
                const state = expired && archiveContainer ? "archived" : record.item.important === true ? "alert" : "current";
                if (state === record.state) return;
                changed = true;
                record.state = state;
                const {card, item} = record;
                card.dataset.status = state === "archived" ? "archived" : "active";
                card.classList.toggle("announcement-archived", state === "archived");
                card.classList.toggle("announcement-important", state === "alert");
                card.querySelector(".announcement-badge").textContent = state === "alert" ? t("important_update", "Important Update") : formatCategory(item.category);
                card.hidden = false;
                const oldFooter = card.querySelector(".auto-archive-footer");
                if (oldFooter) oldFooter.remove();
                if (state === "archived") {
                    const footer = createElement("footer", "announcement-footer auto-archive-footer");
                    footer.appendChild(createElement("span", "announcement-status", t("expiration_archived", "Archived")));
                    card.appendChild(footer);
                    archiveDestination(item.date.slice(0, 4)).appendChild(card);
                } else {
                    (state === "alert" ? alertsContainer : announcementsList).appendChild(card);
                }
            });
            if (!changed && cleanArchive !== null) return;
            if (noAlerts) noAlerts.hidden = Boolean(alertsContainer.querySelector(".announcement-card"));
            if (noAnnouncements) noAnnouncements.hidden = Boolean(announcementsList.querySelector(".announcement-card"));

            // Rebuild filters only when cards move, and remove old listeners.
            const currentCategory = cleanCurrent?.() || "all";
            const archiveCategory = cleanArchive?.() || "all";
            cleanCurrent = initializeFilters(announcementsList, "Filter current announcements", announcementsList, "filter_current", currentCategory) || (() => "all");
            cleanArchive = archive && archiveContainer ? initializeFilters(archive, "Filter archived announcements", archiveContainer, "filter_archive", archiveCategory) || (() => "all") : (() => "all");
        }

        refreshAnnouncements();
        setInterval(refreshAnnouncements, 60000);
        window.addEventListener("focus", refreshAnnouncements);
        document.addEventListener("visibilitychange", () => {
            if (!document.hidden) refreshAnnouncements();
        });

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
