const { webkit } = require("playwright");
const assert = require("node:assert/strict");

async function main() {
    const browser = await webkit.launch();

    try {
        for (const width of [390, 1440]) {
            const page = await browser.newPage({
                viewport: { width, height: 844 }
            });

            const url = "http://127.0.0.1:8000/pages/upcoming_events_calendar.html";

            await page.goto(url);
            await page.locator("#calendar-app").waitFor({
                state: "visible"
            });

            const defaultView = width <= 576 ? "list" : "month";

            assert.equal(
                await page.locator(`#${defaultView}-view`)
                    .getAttribute("aria-pressed"),
                "true"
            );

            console.log(`PASS ${width}px Default ${defaultView} view`);

            await page.locator("#month-view").click();
            assert.equal(
                await page.locator("#calendar").isVisible(),
                true
            );
            console.log(`PASS ${width}px Month view`);

            await page.locator("#list-view").click();
            assert.equal(
                await page.locator("#calendar-list").isVisible(),
                true
            );
            console.log(`PASS ${width}px List view`);

            const title = await page.locator("#calendar-title").innerText();

            await page.locator("#calendar-next").click();

            assert.notEqual(
                await page.locator("#calendar-title").innerText(),
                title
            );
            console.log(`PASS ${width}px Next month`);

            await page.locator("#calendar-prev").click();

            assert.equal(
                await page.locator("#calendar-title").innerText(),
                title
            );
            console.log(`PASS ${width}px Previous month`);

            await page.locator("#event-category").selectOption("worship");

            const event = page.locator("#calendar-list button").first();
            await event.click();

            await page.locator("#event-dialog").waitFor({
                state: "visible"
            });

            assert.ok(
                (await page.locator("#event-dialog-title").innerText()).trim()
            );

            console.log(`PASS ${width}px Event details`);

            const downloadPromise = page.waitForEvent("download");

            await page.locator("#add-to-calendar").click();

            const download = await downloadPromise;

            assert.ok(download.suggestedFilename().endsWith(".ics"));

            console.log(`PASS ${width}px Calendar download`);

            await page.close();
        }

        console.log("\nALL CALENDAR TESTS PASSED");

    } finally {
        await browser.close();
    }
}

main().catch(error => {
    console.error("FAIL:", error.message);
    process.exitCode = 1;
});
