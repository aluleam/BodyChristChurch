const { webkit } = require("playwright");
const assert = require("node:assert/strict");

async function main() {
    const browser = await webkit.launch();

    try {
        for (const width of [390, 1440]) {
            const page = await browser.newPage({
                viewport: { width, height: 844 }
            });

            await page.goto(
                "http://127.0.0.1:8000/pages/gallery.html"
            );

            await page.locator("#gallery-filters").waitFor({
                state: "visible"
            });

            const items = page.locator("#gallery-grid .gallery-item");
            const total = await items.count();

            assert.ok(total > 0);
            console.log(`PASS ${width}px Gallery loaded (${total} photos)`);

            // Verify all photographs load.
            for (const image of await items.locator("img").all()) {
                await image.scrollIntoViewIfNeeded();

                await image.evaluate(img => img.decode());

                assert.ok(await image.evaluate(
                    img => img.complete && img.naturalWidth > 0
                ));
            }

            console.log(`PASS ${width}px All photographs loaded`);

            // Test all available category filters.
            const filters = page.locator("#gallery-filters [data-filter]");

            for (const button of await filters.all()) {
                const category = await button.getAttribute("data-filter");

                await button.click();

                const expected = category === "all"
                    ? total
                    : await items.evaluateAll((elements, category) =>
                        elements.filter(el =>
                            el.dataset.category === category
                        ).length, category);

                const visible = await items.filter({ visible: true }).count();

                assert.equal(visible, expected);

                assert.equal(
                    await button.getAttribute("aria-pressed"),
                    "true"
                );

                assert.equal(
                    await page.locator("#gallery-empty-state").isVisible(),
                    expected === 0
                );

                console.log(`PASS ${width}px Filter ${category}`);
            }

            // Reset gallery.
            await page.locator('[data-filter="all"]').click();

            assert.equal(
                await items.filter({ visible: true }).count(),
                total
            );

            console.log(`PASS ${width}px Gallery reset`);

            // Open photo viewer.
            const firstPhoto = items.first().locator(".gallery-image-link");

            await firstPhoto.click();

            const dialog = page.locator("#gallery-lightbox");

            await dialog.waitFor({ state: "visible" });

            const viewer = page.locator("#lightbox-image");
            const counter = page.locator("#lightbox-counter");

            await viewer.evaluate(img => img.decode());

            assert.equal(
                (await counter.innerText()).trim(),
                `1 / ${total}`
            );

            console.log(`PASS ${width}px Photo viewer opens`);

            // Next photograph.
            await page.locator("#lightbox-next").click();

            assert.equal(
                (await counter.innerText()).trim(),
                `2 / ${total}`
            );

            console.log(`PASS ${width}px Next photograph`);

            // Previous photograph.
            await page.locator("#lightbox-previous").click();

            assert.equal(
                (await counter.innerText()).trim(),
                `1 / ${total}`
            );

            console.log(`PASS ${width}px Previous photograph`);

            // Keyboard navigation.
            await page.keyboard.press("ArrowRight");

            assert.equal(
                (await counter.innerText()).trim(),
                `2 / ${total}`
            );

            await page.keyboard.press("ArrowLeft");

            assert.equal(
                (await counter.innerText()).trim(),
                `1 / ${total}`
            );

            console.log(`PASS ${width}px Keyboard navigation`);

            // Close viewer.
            await page.keyboard.press("Escape");

            await dialog.waitFor({ state: "hidden" });

            console.log(`PASS ${width}px Escape closes viewer`);

            // Test close button.
            await firstPhoto.click();
            await page.locator(".lightbox-close").click();

            await dialog.waitFor({ state: "hidden" });

            console.log(`PASS ${width}px Close button`);

            await page.close();
        }

        console.log("\nALL GALLERY TESTS PASSED");

    } finally {
        await browser.close();
    }
}

main().catch(error => {
    console.error("FAIL:", error.message);
    process.exitCode = 1;
});
