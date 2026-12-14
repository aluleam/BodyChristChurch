
/* =========================================
   BODY OF CHRIST CHURCH
   Interactive Events Calendar
   ========================================= */

"use strict";

document.addEventListener("DOMContentLoaded", async () => {

    const app = document.getElementById("calendar-app");

    if (!app) return;

    const grid = document.getElementById("calendar");
    const list = document.getElementById("calendar-list");
    const title = document.getElementById("calendar-title");
    const status = document.getElementById("calendar-status");
    const category = document.getElementById("event-category");
    const dialog = document.getElementById("event-dialog");

    const monthButton = document.getElementById("month-view");
    const listButton = document.getElementById("list-view");

    let config;
    let selectedEvent = null;
    let currentView = "month";

    const timezone = "America/Chicago";

    const categories = {
        worship: "Worship Service",
        prayer: "Prayer Meeting",
        "bible-study": "Bible Study",
        youth: "Youth Activity",
        outreach: "Community Outreach",
        special: "Special Event"
    };


    /* =====================================
       1. LOAD EVENT DATA
       ===================================== */

    try {

        const response = await fetch("../data/events.json");

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        config = await response.json();

        if (
            !Array.isArray(config.recurringEvents) ||
            !Array.isArray(config.specialEvents)
        ) {
            throw new Error("Invalid event data");
        }

    } catch (error) {

        console.error("Could not load church events:", error);

        return;

    }


    /* =====================================
       2. DATE AND TIME UTILITIES
       ===================================== */

    function getToday() {

        const parts = new Intl.DateTimeFormat("en-US", {
            timeZone: timezone,
            year: "numeric",
            month: "2-digit",
            day: "2-digit"
        }).formatToParts(new Date());

        const get = type =>
            Number(parts.find(part => part.type === type).value);

        return new Date(Date.UTC(
            get("year"),
            get("month") - 1,
            get("day")
        ));

    }

    let currentDate = getToday();

    function dateKey(date) {

        return date.toISOString().slice(0, 10);

    }

    function formatDate(date) {

        return new Intl.DateTimeFormat("en-US", {
            weekday: "long",
            month: "long",
            day: "numeric",
            year: "numeric",
            timeZone: "UTC"
        }).format(new Date(`${date}T00:00:00Z`));

    }

    function formatTime(time) {

        const [hour, minute] = time.split(":").map(Number);

        return `${hour % 12 || 12}:${String(minute).padStart(2, "0")} ${hour >= 12 ? "PM" : "AM"}`;

    }

    function eventTime(event) {

        return `${formatTime(event.startTime)} – ${formatTime(event.endTime)} CT`;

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


    /* =====================================
       3. GENERATE EVENTS
       ===================================== */

    function getEvents(startDate, endDate) {

        const events = [];

        const date = new Date(startDate);

        while (date <= endDate) {

            const key = dateKey(date);

            config.recurringEvents.forEach(event => {

                if (date.getUTCDay() === event.dayOfWeek) {

                    events.push({
                        ...event,
                        date: key
                    });

                }

            });

            config.specialEvents.forEach(event => {

                if (event.date === key) {
                    events.push(event);
                }

            });

            date.setUTCDate(date.getUTCDate() + 1);

        }

        return events.sort((a, b) => {

            const first = `${a.date}T${a.startTime}`;
            const second = `${b.date}T${b.startTime}`;

            return first.localeCompare(second);

        });

    }

    function filterEvents(events) {

        return events.filter(event =>

            category.value === "all" ||
            event.category === category.value

        );

    }


    /* =====================================
       4. EVENT BUTTON
       ===================================== */

    function createEventButton(event) {

        const button = createElement(
            "button",
            `calendar-event ${event.category}`,
            event.title
        );

        button.type = "button";

        button.setAttribute(
            "aria-label",
            `${event.title}, ${formatDate(event.date)}, ${eventTime(event)}`
        );

        button.title = `${event.title} — ${eventTime(event)}`;

        button.addEventListener("click", () => {

            openEvent(event);

        });

        return button;

    }


    /* =====================================
       5. MONTHLY CALENDAR
       ===================================== */

    function renderMonth() {

        grid.replaceChildren();

        const year = currentDate.getUTCFullYear();
        const month = currentDate.getUTCMonth();

        const firstDay = new Date(
            Date.UTC(year, month, 1)
        );

        const lastDay = new Date(
            Date.UTC(year, month + 1, 0)
        );

        const offset = firstDay.getUTCDay();

        const totalCells = Math.ceil(
            (offset + lastDay.getUTCDate()) / 7
        ) * 7;

        const startDate = new Date(
            Date.UTC(year, month, 1 - offset)
        );

        const endDate = new Date(startDate);

        endDate.setUTCDate(
            endDate.getUTCDate() + totalCells - 1
        );

        const events = filterEvents(
            getEvents(startDate, endDate)
        );

        const weekdays = [
            "Sun", "Mon", "Tue", "Wed",
            "Thu", "Fri", "Sat"
        ];

        weekdays.forEach(day => {

            grid.appendChild(
                createElement(
                    "div",
                    "calendar-weekday",
                    day
                )
            );

        });

        const today = dateKey(getToday());

        for (let index = 0; index < totalCells; index++) {

            const date = new Date(startDate);

            date.setUTCDate(
                date.getUTCDate() + index
            );

            const key = dateKey(date);

            const cell = createElement(
                "div",
                "calendar-day"
            );

            if (date.getUTCMonth() !== month) {

                cell.classList.add("is-outside-month");

            }

            if (key === today) {

                cell.classList.add("is-today");

            }

            const dayNumber = createElement(
                "span",
                "calendar-day-number",
                date.getUTCDate()
            );

            cell.appendChild(dayNumber);

            events
                .filter(event => event.date === key)
                .forEach(event => {

                    cell.appendChild(
                        createEventButton(event)
                    );

                });

            grid.appendChild(cell);

        }

    }


    /* =====================================
       6. EVENT LIST AND CARDS
       ===================================== */

    function createEventCard(event) {

        const card = createElement(
            "article",
            "event-card calendar-list-item"
        );

        card.append(
            createElement(
                "span",
                "event-category",
                categories[event.category] || event.category
            ),
            createElement("h3", "", event.title),
            createElement("p", "", formatDate(event.date)),
            createElement("p", "", eventTime(event)),
            createElement("p", "", event.location)
        );

        const button = createElement(
            "button",
            "btn btn-secondary",
            "View Details"
        );

        button.type = "button";

        button.addEventListener("click", () => {

            openEvent(event);

        });

        card.appendChild(button);

        return card;

    }

    function renderList() {

        list.replaceChildren();

        const year = currentDate.getUTCFullYear();
        const month = currentDate.getUTCMonth();

        const start = new Date(
            Date.UTC(year, month, 1)
        );

        const end = new Date(
            Date.UTC(year, month + 1, 0)
        );

        const events = filterEvents(
            getEvents(start, end)
        );

        if (!events.length) {

            list.appendChild(
                createElement(
                    "p",
                    "calendar-notice",
                    "No events are scheduled for this category."
                )
            );

            return;

        }

        events.forEach(event => {

            list.appendChild(createEventCard(event));

        });

    }


    /* =====================================
       7. UPCOMING EVENTS
       ===================================== */

    function renderUpcomingEvents() {

        const container = document.getElementById(
            "upcoming-events-list"
        );

        if (!container) return;

        const start = getToday();
        const end = new Date(start);

        end.setUTCDate(end.getUTCDate() + 90);

        const events = getEvents(start, end).slice(0, 6);

        container.replaceChildren();

        if (!events.length) {

            container.appendChild(
                createElement(
                    "p",
                    "calendar-notice",
                    "No upcoming events are scheduled."
                )
            );

            return;

        }

        events.forEach(event => {

            container.appendChild(
                createEventCard(event)
            );

        });

    }


    /* =====================================
       8. EVENT DETAILS DIALOG
       ===================================== */

    function openEvent(event) {

        selectedEvent = event;

        const details = {
            "event-dialog-category":
                categories[event.category] || event.category,

            "event-dialog-title": event.title,

            "event-dialog-date": formatDate(event.date),

            "event-dialog-time": eventTime(event),

            "event-dialog-location": event.location,

            "event-dialog-description": event.description || ""
        };

        Object.entries(details).forEach(([id, value]) => {

            document.getElementById(id).textContent = value;

        });

        if (!dialog.open) {

            dialog.showModal();

        }

    }

    dialog.addEventListener("click", event => {

        if (event.target === dialog) {

            dialog.close();

        }

    });


    /* =====================================
       9. CALENDAR DOWNLOAD (.ICS)
       ===================================== */

    function escapeICS(value) {

        return String(value)
            .replace(/\\/g, "\\\\")
            .replace(/\r\n|\r|\n/g, "\\n")
            .replace(/;/g, "\\;")
            .replace(/,/g, "\\,");

    }

    function utcStamp(date) {

        return date.toISOString()
            .replace(/[-:]/g, "")
            .replace(/\.\d{3}Z$/, "Z");

    }

    function churchTimeToUTC(date, time) {

        const target = Date.parse(`${date}T${time}:00Z`);

        let guess = target;

        const formatter = new Intl.DateTimeFormat("en-US", {

            timeZone: timezone,
            year: "numeric",
            month: "2-digit",
            day: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
            hourCycle: "h23"

        });

        for (let attempt = 0; attempt < 3; attempt++) {

            const parts = Object.fromEntries(

                formatter.formatToParts(new Date(guess))
                    .map(part => [part.type, part.value])

            );

            const local = Date.UTC(
                Number(parts.year),
                Number(parts.month) - 1,
                Number(parts.day),
                Number(parts.hour),
                Number(parts.minute),
                Number(parts.second)
            );

            const difference = target - local;

            guess += difference;

            if (difference === 0) break;

        }

        return utcStamp(new Date(guess));

    }

    function foldICS(line) {

        const encoder = new TextEncoder();

        let result = "";
        let length = 0;

        for (const character of line) {

            const bytes = encoder.encode(character).length;

            if (length + bytes > 75) {

                result += "\r\n ";
                length = 1;

            }

            result += character;
            length += bytes;

        }

        return result;

    }

    function downloadEvent() {

        if (!selectedEvent) return;

        const event = selectedEvent;

        const lines = [

            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//Body of Christ Church//Events//EN",
            "CALSCALE:GREGORIAN",

            "BEGIN:VEVENT",

            `UID:${escapeICS(event.id)}-${event.date}@bodyofchristchurch.local`,

            `DTSTAMP:${utcStamp(new Date())}`,

            `DTSTART:${churchTimeToUTC(event.date, event.startTime)}`,

            `DTEND:${churchTimeToUTC(event.date, event.endTime)}`,

            `SUMMARY:${escapeICS(event.title)}`,

            `LOCATION:${escapeICS(event.location)}`,

            `DESCRIPTION:${escapeICS(event.description || "")}`,

            "END:VEVENT",
            "END:VCALENDAR"

        ];

        const file = new Blob(
            [lines.map(foldICS).join("\r\n") + "\r\n"],
            { type: "text/calendar;charset=utf-8" }
        );

        const url = URL.createObjectURL(file);

        const link = document.createElement("a");

        link.href = url;

        link.download = `${event.id}-${event.date}.ics`;

        document.body.appendChild(link);

        link.click();
        link.remove();

        setTimeout(() => URL.revokeObjectURL(url), 1000);

    }

    document.getElementById("add-to-calendar")
        .addEventListener("click", downloadEvent);


    /* =====================================
       10. RENDER CALENDAR
       ===================================== */

    function renderCalendar() {

        title.textContent = new Intl.DateTimeFormat(
            "en-US",
            {
                month: "long",
                year: "numeric",
                timeZone: "UTC"
            }
        ).format(currentDate);

        grid.hidden = currentView !== "month";

        list.hidden = currentView !== "list";

        monthButton.setAttribute(
            "aria-pressed",
            String(currentView === "month")
        );

        listButton.setAttribute(
            "aria-pressed",
            String(currentView === "list")
        );

        monthButton.classList.toggle(
            "active",
            currentView === "month"
        );

        listButton.classList.toggle(
            "active",
            currentView === "list"
        );

        if (currentView === "month") {

            renderMonth();

        } else {

            renderList();

        }

        const year = currentDate.getUTCFullYear();
        const month = currentDate.getUTCMonth();

        const events = filterEvents(getEvents(
            new Date(Date.UTC(year, month, 1)),
            new Date(Date.UTC(year, month + 1, 0))
        ));

        status.textContent =
            `${events.length} scheduled events this month. All times are Central Time.`;

    }


    /* =====================================
       11. CALENDAR CONTROLS
       ===================================== */

    function changeMonth(direction) {

        currentDate.setUTCDate(1);

        currentDate.setUTCMonth(
            currentDate.getUTCMonth() + direction
        );

        renderCalendar();

    }

    document.getElementById("calendar-prev")
        .addEventListener("click", () => {

            changeMonth(-1);

        });

    document.getElementById("calendar-next")
        .addEventListener("click", () => {

            changeMonth(1);

        });

    document.getElementById("calendar-today")
        .addEventListener("click", () => {

            currentDate = getToday();

            renderCalendar();

        });

    monthButton.addEventListener("click", () => {

        currentView = "month";

        renderCalendar();

    });

    listButton.addEventListener("click", () => {

        currentView = "list";

        renderCalendar();

    });

    category.addEventListener(
        "change",
        renderCalendar
    );


    /* =====================================
       12. INITIALIZE
       ===================================== */

    if (window.matchMedia("(max-width: 576px)").matches) {

        currentView = "list";

    }

    renderCalendar();

    renderUpcomingEvents();

    app.hidden = false;

    const fallback = document.getElementById(
        "calendar-fallback"
    );

    if (fallback) {

        fallback.hidden = true;

    }

});
