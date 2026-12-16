const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");

const base = "http://127.0.0.1:8000";
const quick = process.argv.includes("--quick");
const desktop = process.argv.includes("--desktop");

const pages = quick
    ? [
        "index.html",
        "pages/contact.html",
        "pages/gallery.html"
    ]
    : [
        "index.html",
        "404.html",
        ...fs.readdirSync("pages")
            .filter(file => file.endsWith(".html"))
            .map(file => `pages/${file}`)
    ];

const mode = desktop ? "desktop" : "mobile";
const output = path.join("performance-reports", mode);

fs.mkdirSync(output, { recursive: true });

const report = [];
const errors = [];

for (const [index, file] of pages.entries()) {
    console.log(`\n[${index + 1}/${pages.length}] Testing ${file}`);

    const reportPath = path.resolve(
        output,
        file.replaceAll("/", "_").replace(".html", ".json")
    );

    try {
        const args = [
            `${base}/${file}`,
            "--only-categories=performance",
            "--output=json",
            `--output-path=${reportPath}`,
            "--chrome-flags=--headless",
            "--quiet"
        ];

        if (desktop) {
            args.push("--preset=desktop");
        }

        execFileSync(
            "./node_modules/.bin/lighthouse",
            args,
            {
                stdio: "inherit",
                timeout: 180000
            }
        );

        const data = JSON.parse(
            fs.readFileSync(reportPath, "utf8")
        );

        if (data.runtimeError ||
            data.categories?.performance?.score == null) {
            throw new Error(
                data.runtimeError?.message || "Missing performance score"
            );
        }

        const audits = data.audits;

        const result = {
            page: file,
            mode,
            score: Math.round(
                data.categories.performance.score * 100
            ),
            lcp: audits["largest-contentful-paint"].displayValue,
            fcp: audits["first-contentful-paint"].displayValue,
            cls: audits["cumulative-layout-shift"].displayValue,
            tbt: audits["total-blocking-time"].displayValue,
            speedIndex: audits["speed-index"].displayValue,
            size: audits["total-byte-weight"]?.displayValue
        };

        report.push(result);

        const status = result.score >= 90
            ? "PASS"
            : "NEEDS IMPROVEMENT";

        console.log(`${status}: ${result.score}/100`);
        console.log(`  LCP: ${result.lcp}`);
        console.log(`  FCP: ${result.fcp}`);
        console.log(`  CLS: ${result.cls}`);
        console.log(`  TBT: ${result.tbt}`);
        console.log(`  Page size: ${result.size}`);

    } catch (error) {
        errors.push({
            page: file,
            error: error.message
        });

        console.log(`ERROR ${file}: ${error.message}`);
    }
}

const average = report.length
    ? Math.round(
        report.reduce((sum, row) => sum + row.score, 0)
        / report.length
    )
    : null;

console.log("\nPERFORMANCE TEST RESULTS");
console.log("------------------------");
console.log(`Mode: ${mode}`);
console.log(`Completed: ${report.length}`);
console.log(`Average score: ${average ?? "N/A"}`);
console.log(`Good: ${report.filter(r => r.score >= 90).length}`);
console.log(`Needs improvement: ${
    report.filter(r => r.score >= 50 && r.score < 90).length
}`);
console.log(`Poor: ${report.filter(r => r.score < 50).length}`);
console.log(`Errors: ${errors.length}`);

console.table(report.map(r => ({
    Page: r.page,
    Score: r.score,
    LCP: r.lcp,
    CLS: r.cls,
    Size: r.size
})));

fs.writeFileSync(
    path.join(output, quick ? "quick-summary.json" : "summary.json"),
    JSON.stringify({ average, report, errors }, null, 2)
);

console.log(`Reports saved to ${output}/`);

if (errors.length) {
    process.exitCode = 1;
}
