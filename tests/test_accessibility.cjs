const { chromium } = require("playwright");
const { AxeBuilder } = require("@axe-core/playwright");
const fs = require("node:fs");

const base = "http://127.0.0.1:8000";

const pages = [
    "index.html",
    "404.html",
    ...fs.readdirSync("pages")
        .filter(file => file.endsWith(".html"))
        .map(file => `pages/${file}`)
];

const report = [];
const errors = [];

async function main() {
    const browser = await chromium.launch();

    try {
        for (const width of [390, 1440]) {
            const context = await browser.newContext({
                viewport: { width, height: 844 }
            });

            const page = await context.newPage();

            for (const file of pages) {
                try {
                    await page.goto(`${base}/${file}`, {
                        waitUntil: "domcontentloaded",
                        timeout: 15000
                    });

                    await page.waitForFunction(() =>
                        localStorage.getItem("churchLanguage") === "en"
                    );

                    await page.evaluate(() => document.fonts.ready);

                    const results = await new AxeBuilder({ page })
                        .withTags([
                            "wcag2a",
                            "wcag2aa",
                            "wcag21a",
                            "wcag21aa"
                        ])
                        .analyze();

                    report.push({
                        page: file,
                        width,
                        violations: results.violations.map(v => ({
                            id: v.id,
                            impact: v.impact,
                            description: v.description,
                            help: v.help,
                            helpUrl: v.helpUrl,
                            elements: v.nodes.map(node => ({
                                target: node.target,
                                html: node.html,
                                summary: node.failureSummary
                            }))
                        }))
                    });

                    if (results.violations.length === 0) {
                        console.log(`PASS ${width}px ${file}`);
                    } else {
                        console.log(
                            `FAIL ${width}px ${file} - ` +
                            `${results.violations.length} violated rules`
                        );

                        for (const violation of results.violations) {
                            console.log(
                                `  [${violation.impact}] ` +
                                `${violation.id}: ` +
                                `${violation.nodes.length} elements`
                            );
                        }
                    }

                } catch (error) {
                    errors.push({
                        page: file,
                        width,
                        error: error.message
                    });

                    console.log(
                        `ERROR ${width}px ${file}: ${error.message}`
                    );
                }
            }

            await context.close();
        }

    } finally {
        await browser.close();
    }

    const failed = report.filter(
        result => result.violations.length > 0
    );

    const severity = {
        critical: 0,
        serious: 0,
        moderate: 0,
        minor: 0
    };

    const rules = new Set();

    for (const result of report) {
        for (const violation of result.violations) {
            rules.add(violation.id);

            if (violation.impact in severity) {
                severity[violation.impact] += violation.elements.length;
            }
        }
    }

    const summary = {
        scans: report.length,
        passed: report.length - failed.length,
        failed: failed.length,
        errors: errors.length,
        uniqueRulesViolated: rules.size,
        severity
    };

    fs.writeFileSync(
        "accessibility-report.json",
        JSON.stringify({ summary, report, errors }, null, 2)
    );

    console.log("\nACCESSIBILITY TEST RESULTS");
    console.log("--------------------------");
    console.log(`Scans completed: ${summary.scans}`);
    console.log(`Passed: ${summary.passed}`);
    console.log(`Failed: ${summary.failed}`);
    console.log(`Errors: ${summary.errors}`);
    console.log(`Unique rules violated: ${rules.size}`);

    console.log("\nAffected elements by severity:");

    for (const [level, count] of Object.entries(severity)) {
        console.log(`${level}: ${count}`);
    }

    console.log("\nReport: accessibility-report.json");

    if (failed.length || errors.length) {
        process.exitCode = 1;
    }
}

main().catch(error => {
    console.error("FAIL:", error.message);
    process.exitCode = 1;
});
