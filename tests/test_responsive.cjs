const { webkit, chromium } = require("playwright");
const fs = require("fs");
const { spawn } = require("child_process");

const quick = process.argv.includes("--quick");

const pages = [
    "index.html",
    "404.html",
    ...fs.readdirSync("pages")
        .filter(file => file.endsWith(".html"))
        .map(file => `pages/${file}`)
];

const widths = quick ? [390] : [320, 375, 390, 430, 768, 1440];
const languages = quick ? ["en"] : ["en", "fr", "sw"];
const engines = quick ? { webkit } : { webkit, chromium };
const results = [];

const server = spawn("python3", [
    "-m", "http.server", "8765",
    "--bind", "127.0.0.1"
], { stdio: "ignore" });

async function main() {
    await new Promise(resolve => setTimeout(resolve, 1500));

    for (const [name, engine] of Object.entries(engines)) {
        const browser = await engine.launch();

        try {
            for (const width of widths) {
                for (const language of languages) {
                    const page = await browser.newPage({
                        viewport: { width, height: 844 }
                    });

                    await page.route("**/*", route => {
                        if (route.request().url().startsWith(
                            "http://127.0.0.1:8765/"
                        )) {
                            return route.continue();
                        }
                        return route.abort();
                    });

                    await page.addInitScript(lang => {
                        localStorage.setItem("churchLanguage", lang);
                    }, language);

                    for (const file of pages) {
                        try {
                            await page.goto(
                                `http://127.0.0.1:8765/${file}`,
                                { waitUntil: "load", timeout: 15000 }
                            );

                            await page.waitForTimeout(500);

                            const result = await page.evaluate(() => {
                                const width = document.documentElement.clientWidth;
                                const actual = document.documentElement.scrollWidth;

                                const elements = [...document.querySelectorAll("body *")]
                                    .map(el => {
                                        const rect = el.getBoundingClientRect();

                                        return {
                                            tag: el.tagName,
                                            id: el.id,
                                            class: el.getAttribute("class"),
                                            right: Math.round(rect.right),
                                            width: Math.round(rect.width)
                                        };
                                    })
                                    .filter(el => el.right > width + 2 && el.width > 0)
                                    .sort((a, b) => b.right - a.right)
                                    .slice(0, 20);

                                return {
                                    viewport: width,
                                    documentWidth: actual,
                                    overflow: actual - width,
                                    language: document.documentElement.lang,
                                    elements
                                };
                            });

                            const failed = result.overflow > 2;
                            const status = failed ? "FAIL" : "PASS";

                            console.log(
                                `${status} ${name} ${width}px ${language} ${file}` +
                                (failed ? ` (+${result.overflow}px)` : "")
                            );

                            results.push({
                                browser: name,
                                width,
                                requestedLanguage: language,
                                file,
                                ...result
                            });
                        } catch (error) {
                            console.log(`ERROR ${file}: ${error.message}`);
                            results.push({
                                browser: name,
                                width,
                                requestedLanguage: language,
                                file,
                                error: error.message
                            });
                        }
                    }

                    await page.close();
                }
            }
        } finally {
            await browser.close();
        }
    }
}

main().catch(error => {
    console.error(error);
    process.exitCode = 1;
}).finally(() => {
    server.kill();

    fs.writeFileSync(
        "responsive-report.json",
        JSON.stringify(results, null, 2)
    );

    const failed = results.filter(r => r.overflow > 2);
    const errors = results.filter(r => r.error);

    console.log("\nRESPONSIVE TEST RESULTS");
    console.log("-----------------------");
    console.log(`Tests: ${results.length}`);
    console.log(`Overflow failures: ${failed.length}`);
    console.log(`Errors: ${errors.length}`);
    console.log("Report: responsive-report.json");

    if (failed.length || errors.length) process.exitCode = 1;
});
