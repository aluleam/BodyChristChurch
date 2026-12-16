const { webkit } = require("playwright");
const assert = require("node:assert/strict");

const base = "http://127.0.0.1:8000";

const christmas = "Christmas Celebration & Choir Fellowship 2026";
const sunday = "Sunday Worship Service";

const scenarios = [
    {
        name: "Before event",
        date: "2026-12-25T12:00:00-06:00",
        expired: false
    },
    {
        name: "During event",
        date: "2026-12-25T14:00:00-06:00",
        expired: false
    },
    {
        name: "Exact ending time",
        date: "2026-12-25T16:00:00-06:00",
        expired: true
    },
    {
        name: "After event",
        date: "2026-12-25T17:00:00-06:00",
        expired: true
    }
];

async function main() {
    const browser = await webkit.launch();

    try {
        for (const scenario of scenarios) {
            const page = await browser.newPage({
                viewport: { width: 390, height: 844 },
                timezoneId: "America/Denver"
            });

            await page.route("**/*", route => {
                if (route.request().url().startsWith(base + "/")) {
                    return route.continue();
                }
                return route.abort();
            });

            await page.clock.setFixedTime(new Date(scenario.date));

            console.log(`\nTesting: ${scenario.name}`);

            // Homepage featured event.
            await page.goto(`${base}/index.html`);

            await page.waitForFunction(
                ({ expired, christmas }) => {
                    const section = document.querySelector("#events");
                    const title = document.querySelector(
                        "#featured-event-title"
                    );

                    return expired
                        ? section?.hidden === true
                        : section?.hidden === false &&
                          title?.textContent.trim() === christmas;
                },
                { expired: scenario.expired, christmas }
            );

            console.log("PASS Homepage event expiration");

            // Announcements and archive.
            await page.goto(`${base}/pages/changes.html`);

            const announcement = page.locator(
                '.announcement-card[data-date="2026-12-13"]'
            ).filter({ hasText: christmas });

            await announcement.waitFor({ state: "attached" });

            assert.equal(
                await announcement.getAttribute("data-status"),
                scenario.expired ? "archived" : "active"
            );

            console.log("PASS Announcement status");

            assert.equal(
                await announcement.evaluate(
                    el => Boolean(el.closest("#archive"))
                ),
                scenario.expired
            );

            console.log("PASS Announcement archive location");

            // Upcoming and historical calendar.
            await page.goto(
                `${base}/pages/upcoming_events_calendar.html`
            );

            await page.locator("#calendar-app").waitFor({
                state: "visible"
            });

            const upcoming = page.locator("#upcoming-events-list");

            assert.equal(
                (await upcoming.innerText()).includes(christmas),
                !scenario.expired
            );

            console.log("PASS Upcoming event expiration");

            assert.ok(
                (await upcoming.innerText()).includes(sunday)
            );

            console.log("PASS Recurring Sunday worship");

            await page.locator("#list-view").click();

            assert.ok(
                (await page.locator("#calendar-list").innerText())
                    .includes(christmas)
            );

            console.log("PASS Historical calendar event preserved");

            await page.close();
        }

        console.log("\nALL EXPIRATION TESTS PASSED");

    } finally {
        await browser.close();
    }
}

main().catch(error => {
    console.error("FAIL:", error.message);
    process.exitCode = 1;
});
