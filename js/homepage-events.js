/* =========================================
   BODY OF CHRIST CHURCH
   Automatic Homepage Featured Event
   ========================================= */

document.addEventListener("DOMContentLoaded", async () => {

    const section = document.getElementById("events");

    const title = document.getElementById(
        "featured-event-title"
    );

    const date = document.getElementById(
        "featured-event-date"
    );

    const time = document.getElementById(
        "featured-event-time"
    );

    const description = document.getElementById(
        "featured-event-description"
    );

    if (!section || !title || !date || !time || !description) {
        return;
    }


    /* Get current date and time in the church timezone */

    function getChurchDateTime(timezone) {

        const formatter = new Intl.DateTimeFormat("en-US", {
            timeZone: timezone,
            year: "numeric",
            month: "2-digit",
            day: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
            hourCycle: "h23"
        });

        const parts = Object.fromEntries(
            formatter.formatToParts(new Date())
                .map(part => [part.type, part.value])
        );

        return (
            `${parts.year}-${parts.month}-${parts.day}` +
            `T${parts.hour}:${parts.minute}`
        );
    }


    /* Format event date */

    function formatDate(value, locale) {

        const eventDate = new Date(
            `${value}T12:00:00Z`
        );

        return new Intl.DateTimeFormat(locale, {
            weekday: "long",
            month: "long",
            day: "numeric",
            year: "numeric",
            timeZone: "UTC"
        }).format(eventDate);
    }


    /* Format event time */

    function formatTime(value, locale) {

        return new Intl.DateTimeFormat(locale, {
            hour: "numeric",
            minute: "2-digit",
            timeZone: "UTC"
        }).format(
            new Date(`2000-01-01T${value}:00Z`)
        );
    }


    /* Load special events */

    try {

        const response = await fetch("data/events.json", { cache: "no-store" });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();

        const timezone = data.timezone || "America/Chicago";

        function renderFeaturedEvent() {

            const now = getChurchDateTime(timezone);

            const events = (data.specialEvents || [])

                .filter(event =>
                    /^\d{4}-\d{2}-\d{2}$/.test(event.date) &&
                    /^\d{2}:\d{2}$/.test(event.startTime) &&
                    /^\d{2}:\d{2}$/.test(event.endTime) &&
                    event.title
                )

                .filter(event => {

                    const eventEnd = (
                        `${event.date}T${event.endTime}`
                    );

                    return eventEnd > now;
                })

                .sort((first, second) => {

                    const firstStart = (
                        `${first.date}T${first.startTime}`
                    );

                    const secondStart = (
                        `${second.date}T${second.startTime}`
                    );

                    return firstStart.localeCompare(
                        secondStart
                    );
                });

            if (!events.length) {

                section.hidden = true;
                return;
            }

            const event = events[0];

            const language = document.documentElement.lang || "en";

            const locales = {
                en: "en-US",
                fr: "fr-FR",
                sw: "sw-KE"
            };

            const locale = locales[language] || "en-US";

            const translated = event.translations?.[language] || {};

            title.textContent = translated.title || event.title;

            date.textContent = formatDate(event.date, locale);

            time.textContent = (
                `${formatTime(event.startTime, locale)} – ` +
                `${formatTime(event.endTime, locale)}` +
                (
                    timezone === "America/Chicago"
                        ? ({
                            en: " Central Time",
                            fr: ", heure du Centre des États-Unis",
                            sw: ", saa za eneo la Kati la Marekani"
                        }[language] || " Central Time")
                        : ` (${timezone})`
                )
            );

            description.textContent =
                translated.description || event.description || "";

            section.hidden = false;
        }

        renderFeaturedEvent();

        // Recheck expiration every minute.
        setInterval(renderFeaturedEvent, 60000);

        document.addEventListener(
            "church-language-changed",
            renderFeaturedEvent
        );

    } catch (error) {

        console.error(
            "Unable to load homepage events:",
            error
        );

        section.hidden = true;
    }

});
