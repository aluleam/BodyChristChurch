const { webkit } = require("playwright");
const assert = require("node:assert/strict");

const base = "http://127.0.0.1:8000";
const videoId = "abcdefghijk";
const now = new Date("2026-12-20T12:00:00-06:00");

const videos = Array.from({ length: 8 }, (_, i) => ({
    id: `testvideo${String(i).padStart(2, "0")}`,
    title: `Test Sermon ${i + 1}`,
    publishedAt: "2026-12-13T20:00:00Z"
}));

const fresh = {
    available: true,
    updatedAt: now.toISOString(),
    live: null,
    videos
};

const scenarios = [
    {
        name: "Offline",
        snapshot: fresh,
        status: "scheduled",
        player: false,
        archive: 6
    },
    {
        name: "Live broadcast",
        snapshot: {
            ...fresh,
            live: { id: videoId, embeddable: true }
        },
        status: "live",
        player: true,
        archive: 6
    },
    {
        name: "Embedding disabled",
        snapshot: {
            ...fresh,
            live: { id: videoId, embeddable: false }
        },
        status: "live",
        player: false,
        archive: 6
    },
    {
        name: "Outdated YouTube data",
        snapshot: {
            ...fresh,
            updatedAt: "2026-12-19T12:00:00Z",
            live: { id: videoId, embeddable: true }
        },
        status: "scheduled",
        player: false,
        archive: 0
    },
    {
        name: "Invalid video ID",
        snapshot: {
            ...fresh,
            live: { id: "invalid-id", embeddable: true }
        },
        status: "scheduled",
        player: false,
        archive: 6
    },
    {
        name: "YouTube data unavailable",
        snapshot: {
            available: false,
            updatedAt: null,
            live: null,
            videos: []
        },
        status: "scheduled",
        player: false,
        archive: 0
    },
    {
        name: "Server failure",
        failure: true,
        status: "scheduled",
        player: false,
        archive: 0
    },
    {
        name: "Sunday worship hours",
        date: "2026-12-20T14:00:00-06:00",
        snapshot: fresh,
        status: "service-time",
        player: false,
        archive: 0
    }
];

async function main() {
    const browser = await webkit.launch();

    try {
        for (const width of [390, 1440]) {
            for (const scenario of scenarios) {
                const page = await browser.newPage({
                    viewport: { width, height: 844 },
                    timezoneId: "America/Denver"
                });

                await page.clock.setFixedTime(
                    scenario.date ? new Date(scenario.date) : now
                );

                await page.route("**/*", async route => {
                    const url = new URL(route.request().url());

                    if (url.pathname.endsWith("/data/youtube.json") &&
                        url.origin === base) {

                        if (scenario.failure) {
                            return route.fulfill({
                                status: 503,
                                body: "Unavailable"
                            });
                        }

                        return route.fulfill({
                            status: 200,
                            contentType: "application/json",
                            body: JSON.stringify(scenario.snapshot)
                        });
                    }

                    if (url.origin === base) {
                        return route.continue();
                    }

                    return route.abort();
                });

                const response = page.waitForResponse(
                    res => res.url() === `${base}/data/youtube.json`
                );

                await page.goto(`${base}/pages/livestream.html`);
                await response;

                await page.waitForFunction(
                    expected => {
                        const status = document.querySelector(
                            "#broadcast-status"
                        );
                        const grid = document.querySelector("#sermon-grid");
                        return status?.dataset.status === expected.status &&
                            grid?.querySelectorAll(".archive-card").length
                                === expected.archive;
                    },
                    scenario
                );

                const prefix = `${width}px ${scenario.name}`;

                assert.equal(
                    await page.locator("#broadcast-status")
                        .getAttribute("data-status"),
                    scenario.status
                );

                console.log(`PASS ${prefix} Broadcast status`);

                assert.equal(
                    await page.locator("#embedded-player").isVisible(),
                    scenario.player
                );

                assert.equal(
                    await page.locator("#video-placeholder").isVisible(),
                    !scenario.player
                );

                console.log(`PASS ${prefix} Player visibility`);

                assert.equal(
                    await page.locator("#sermon-grid .archive-card").count(),
                    scenario.archive
                );

                console.log(`PASS ${prefix} Sermon archive`);

                if (scenario.player) {
                    assert.equal(
                        await page.locator("#embedded-player iframe")
                            .getAttribute("src"),
                        `https://www.youtube.com/embed/${videoId}`
                    );

                    await page.locator("#refresh-stream").click();

                    assert.ok(
                        (await page.locator("#player-message")
                            .innerText()).trim()
                    );

                    console.log(`PASS ${prefix} Player refresh`);
                }

                if (scenario.archive > 0) {
                    const links = page.locator(
                        "#sermon-grid .archive-card a"
                    );

                    for (let i = 0; i < scenario.archive; i++) {
                        assert.equal(
                            await links.nth(i).getAttribute("href"),
                            `https://www.youtube.com/watch?v=${videos[i].id}`
                        );
                    }

                    console.log(`PASS ${prefix} Sermon links`);
                }

                if (scenario.status === "live") {
                    const links = page.locator(
                        ".livestream-main a[data-youtube-live]"
                    );

                    assert.ok(await links.count() > 0);

                    for (const link of await links.all()) {
                        assert.equal(
                            await link.getAttribute("href"),
                            `https://www.youtube.com/watch?v=${videoId}`
                        );
                    }

                    console.log(`PASS ${prefix} Direct livestream links`);
                }

                await page.close();
            }
        }

        console.log("\nALL LIVESTREAM TESTS PASSED");

    } finally {
        await browser.close();
    }
}

main().catch(error => {
    console.error("FAIL:", error.message);
    process.exitCode = 1;
});
