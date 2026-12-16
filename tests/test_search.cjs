const { webkit } = require("playwright");
const assert = require("node:assert/strict");

const base = "http://127.0.0.1:8000";

const configs = [
    {
        name: "Blog",
        path: "blog.html",
        items: ".blog-post[data-category]",
        filters: ".blog-filter-controls",
        empty: "#no-results",
        reset: ".blog-filter-controls .btn-secondary"
    },
    {
        name: "Resources",
        path: "resources.html",
        items: "#resource-grid .resource-card",
        filters: "#resource-filters",
        empty: "#resource-empty-state",
        reset: "#reset-resource-filters"
    }
];

async function main() {
    const browser = await webkit.launch();

    try {
        for (const width of [390, 1440]) {
            for (const config of configs) {
                const page = await browser.newPage({
                    viewport: { width, height: 844 }
                });

                const prefix = `${width}px ${config.name}`;

                await page.goto(`${base}/pages/${config.path}`);

                const search = page.locator("#search-input");
                const items = page.locator(config.items);
                const filters = page.locator(config.filters);

                await filters.waitFor({ state: "visible" });

                const total = await items.count();

                assert.ok(total > 0);

                const visibleCount = () =>
                    items.filter({ visible: true }).count();

                assert.equal(await visibleCount(), total);

                console.log(`PASS ${prefix} Loaded ${total} items`);

                // Test every category.
                for (const button of await filters
                    .locator("[data-filter]").all()) {

                    const category = await button.getAttribute(
                        "data-filter"
                    );

                    await button.click();

                    const expected = category === "all"
                        ? total
                        : await items.evaluateAll((elements, category) =>
                            elements.filter(el =>
                                el.dataset.category === category
                            ).length, category);

                    assert.equal(await visibleCount(), expected);

                    assert.equal(
                        await button.getAttribute("aria-pressed"),
                        "true"
                    );

                    console.log(`PASS ${prefix} Filter ${category}`);
                }

                await filters.locator('[data-filter="all"]').click();

                // Find a valid search term from the page.
                const category = await items.first()
                    .getAttribute("data-category");

                const keyword = category.split("-")[0];

                await search.fill(keyword);

                assert.ok(await visibleCount() > 0);

                console.log(`PASS ${prefix} Matching search`);

                // Test uppercase search.
                const originalCount = await visibleCount();

                await search.fill(keyword.toUpperCase());

                assert.equal(await visibleCount(), originalCount);

                console.log(`PASS ${prefix} Case-insensitive search`);

                // Test search and category together.
                await filters.locator(
                    `[data-filter="${category}"]`
                ).click();

                const expected = await items.evaluateAll(
                    (elements, category) =>
                        elements.filter(el =>
                            el.dataset.category === category
                        ).length,
                    category
                );

                assert.equal(await visibleCount(), expected);

                console.log(`PASS ${prefix} Combined search and filter`);

                // Test unmatched search.
                await search.fill("zzzz_no_matching_result_9999");

                assert.equal(await visibleCount(), 0);

                assert.equal(
                    await page.locator(config.empty).isVisible(),
                    true
                );

                console.log(`PASS ${prefix} No results handling`);

                // Reset everything.
                await page.locator(config.reset).click();

                assert.equal(await search.inputValue(), "");
                assert.equal(await visibleCount(), total);

                assert.equal(
                    await page.locator(config.empty).isVisible(),
                    false
                );

                assert.equal(
                    await filters.locator('[data-filter="all"]')
                        .getAttribute("aria-pressed"),
                    "true"
                );

                console.log(`PASS ${prefix} Reset filters`);

                await page.close();
            }
        }

        console.log("\nALL SEARCH AND FILTER TESTS PASSED");

    } finally {
        await browser.close();
    }
}

main().catch(error => {
    console.error("FAIL:", error.message);
    process.exitCode = 1;
});
