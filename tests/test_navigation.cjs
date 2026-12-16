const { webkit } = require("playwright");
const assert = require("node:assert/strict");

const base = "http://127.0.0.1:8000";

const churchNames = {
    en: "Body of Christ Church",
    fr: "Église du Corps du Christ",
    sw: "Kanisa Mwili wa Kristo"
};

async function main() {
    const browser = await webkit.launch();

    try {
        for (const width of [390, 1440]) {
            const page = await browser.newPage({
                viewport: { width, height: 844 }
            });

            await page.goto(`${base}/index.html`);

            const menu = page.locator(
                ".site-header .menu-toggle, " +
                ".site-header .mobile-menu-toggle, " +
                ".site-header .nav-toggle"
            ).first();

            const nav = page.locator(".main-navigation");

            await page.locator("html.navigation-ready").waitFor();

            async function openMenu() {
                if (width === 390 &&
                    await menu.getAttribute("aria-expanded") !== "true") {
                    await menu.click();
                }
            }

            if (width === 390) {
                await openMenu();

                assert.equal(await nav.isVisible(), true);
                console.log("PASS Mobile menu opens");

                await menu.click();

                assert.equal(await nav.isVisible(), false);
                console.log("PASS Mobile menu closes");
            }

            await openMenu();

            const dropdowns = nav.locator(".nav-dropdown");

            for (let i = 0; i < await dropdowns.count(); i++) {
                const dropdown = dropdowns.nth(i);
                const button = dropdown.locator(".nav-dropdown-toggle");
                const submenu = dropdown.locator(".nav-submenu");

                await button.click();

                assert.equal(
                    await button.getAttribute("aria-expanded"),
                    "true"
                );

                assert.equal(await submenu.isVisible(), true);

                await page.keyboard.press("Escape");

                assert.equal(
                    await button.getAttribute("aria-expanded"),
                    "false"
                );

                console.log(
                    `PASS ${width}px Dropdown ${i + 1}`
                );
            }

            for (const lang of ["fr", "sw", "en"]) {
                await openMenu();

                await page.locator("#language-selector")
                    .selectOption(lang);

                await page.waitForFunction(
                    expected =>
                        document.documentElement.lang === expected &&
                        localStorage.getItem("churchLanguage") === expected,
                    lang
                );

                assert.equal(
                    (await page.locator(".church-name")
                        .first().innerText()).trim(),
                    churchNames[lang]
                );

                console.log(`PASS ${width}px Language ${lang}`);

                await page.goto(`${base}/pages/contact.html`);

                await page.waitForFunction(
                    expected =>
                        window.churchI18n?.language === expected &&
                        document.documentElement.lang === expected &&
                        document.querySelector(".church-name")
                            ?.textContent.trim() ===
                            {
                                en: "Body of Christ Church",
                                fr: "Église du Corps du Christ",
                                sw: "Kanisa Mwili wa Kristo"
                            }[expected],
                    lang
                );

                console.log(
                    `PASS ${width}px Language persistence ${lang}`
                );
            }

            await openMenu();

            const about = nav.locator(".nav-dropdown").first();

            await about.locator(".nav-dropdown-toggle").click();

            await about.locator('a[href$="aboutus.html"]').click();

            await page.waitForURL("**/pages/aboutus.html");

            console.log(`PASS ${width}px Navigation to About Us`);

            await page.close();
        }

        console.log("\nALL NAVIGATION AND LANGUAGE TESTS PASSED");

    } finally {
        await browser.close();
    }
}

main().catch(error => {
    console.error("FAIL:", error.message);
    process.exitCode = 1;
});
