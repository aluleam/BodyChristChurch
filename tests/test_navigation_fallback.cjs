const { chromium } = require("playwright");
const assert = require("node:assert/strict");

(async () => {
    const browser = await chromium.launch();

    try {
        for (const mode of [
            "normal",
            "blocked-script",
            "javascript-disabled"
        ]) {
            const context = await browser.newContext({
                viewport: { width: 390, height: 844 },
                javaScriptEnabled: mode !== "javascript-disabled"
            });

            const page = await context.newPage();

            if (mode === "blocked-script") {
                await page.route(
                    "**/navigation.js*",
                    route => route.abort()
                );
            }

            await page.goto(
                "http://127.0.0.1:8000/index.html"
            );

            if (mode === "normal") {
                const toggle = page.locator(
                    ".menu-toggle, .mobile-menu-toggle, .nav-toggle"
                ).first();

                await toggle.click();
            }

            const navigation = page.locator(".main-navigation");

            await navigation.waitFor({
                state: "visible",
                timeout: 10000
            });

            assert(await navigation.isVisible());

            console.log(`PASS: ${mode}`);

            await context.close();
        }

        console.log("\nALL NAVIGATION FALLBACK TESTS PASSED");

    } finally {
        await browser.close();
    }
})().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
