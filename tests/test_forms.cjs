const { webkit } = require("playwright");
const assert = require("node:assert/strict");

const base = "http://127.0.0.1:8000";

const configs = [
    {
        name: "Contact",
        path: "contact.html",
        form: "#church-contact-form",
        button: "#submit-button",
        status: "#form-status"
    },
    {
        name: "Membership",
        path: "membership.html",
        form: "#membership-form",
        button: "#submit-membership",
        status: "#membership-form-status"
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

                let submissions = 0;
                let responseCode = 200;
                let responseBody = { ok: true };
                let networkFailure = false;

                // Block external requests and simulate Formspree.
                await page.route("**/*", async route => {
                    const url = new URL(route.request().url());

                    if (url.hostname === "formspree.io" &&
                        route.request().method() === "POST") {

                        submissions++;

                        if (networkFailure) {
                            return route.abort();
                        }

                        return route.fulfill({
                            status: responseCode,
                            contentType: "application/json",
                            headers: {
                                "Access-Control-Allow-Origin": "*"
                            },
                            body: JSON.stringify(responseBody)
                        });
                    }

                    if (url.origin === base) {
                        return route.continue();
                    }

                    return route.abort();
                });

                await page.goto(`${base}/pages/${config.path}`);

                const form = page.locator(config.form);
                const button = page.locator(config.button);
                const status = page.locator(config.status);

                // Required fields.
                await button.click();

                assert.equal(
                    await form.evaluate(el => el.checkValidity()),
                    false
                );

                assert.equal(submissions, 0);

                console.log(`PASS ${prefix} Empty form rejected`);

                // Fill basic information.
                await page.locator("#first-name").fill("Test");
                await page.locator("#last-name").fill("User");

                // Invalid email.
                await page.locator("#email").fill("invalid-email");

                assert.equal(
                    await page.locator("#email").evaluate(
                        el => el.checkValidity()
                    ),
                    false
                );

                console.log(`PASS ${prefix} Invalid email rejected`);

                await page.locator("#email").fill("test@example.com");

                assert.equal(
                    await page.locator("#email").evaluate(
                        el => el.checkValidity()
                    ),
                    true
                );

                console.log(`PASS ${prefix} Valid email accepted`);

                // Invalid phone.
                await page.locator("#phone").fill("123");

                assert.equal(
                    await page.locator("#phone").evaluate(
                        el => el.checkValidity()
                    ),
                    false
                );

                console.log(`PASS ${prefix} Invalid phone rejected`);

                // Phone required when selected.
                await page.locator("#phone").fill("");
                await page.locator("#contact-phone").check();

                assert.equal(
                    await page.locator("#phone").evaluate(
                        el => el.required
                    ),
                    true
                );

                assert.equal(
                    await page.locator("#phone").evaluate(
                        el => el.checkValidity()
                    ),
                    false
                );

                console.log(`PASS ${prefix} Conditional phone requirement`);

                await page.locator("#phone").fill("6055550123");

                assert.equal(
                    await page.locator("#phone").evaluate(
                        el => el.checkValidity()
                    ),
                    true
                );

                console.log(`PASS ${prefix} Valid phone accepted`);

                // Fill remaining fields.
                await page.locator("#message").fill(
                    "Automated website test. No real submission."
                );

                if (config.name === "Contact") {
                    await page.locator("#inquiry-type")
                        .selectOption("general-inquiry");

                    await page.locator("#subject")
                        .fill("Automated test");
                }

                // Required consent checkboxes.
                for (const checkbox of await form
                    .locator('input[type="checkbox"][required]').all()) {
                    await checkbox.check();
                }

                assert.equal(
                    await form.evaluate(el => el.checkValidity()),
                    true
                );

                console.log(`PASS ${prefix} Completed form is valid`);

                // Simulate server validation error.
                responseCode = 422;
                responseBody = {
                    errors: [{ message: "Test error" }]
                };

                await button.click();

                await status.and(
                    page.locator(".is-error")
                ).waitFor({ state: "visible" });

                await page.waitForFunction(
                    selector => !document.querySelector(selector).disabled,
                    config.button
                );

                assert.equal(submissions, 1);

                console.log(`PASS ${prefix} Server error handled`);

                // Simulate rate limiting.
                responseCode = 429;
                responseBody = { error: "Rate limit" };

                await button.click();

                await page.waitForFunction(selector => {
                    const el = document.querySelector(selector);
                    return el.textContent.includes("Too many");
                }, config.status);

                await page.waitForFunction(
                    selector => !document.querySelector(selector).disabled,
                    config.button
                );

                assert.equal(submissions, 2);

                console.log(`PASS ${prefix} Rate limit handled`);

                // Simulate connection failure.
                networkFailure = true;

                await button.click();

                await page.waitForFunction(selector => {
                    const el = document.querySelector(selector);
                    return el.textContent.toLowerCase()
                        .includes("connection");
                }, config.status);

                await page.waitForFunction(
                    selector => !document.querySelector(selector).disabled,
                    config.button
                );

                assert.equal(submissions, 3);

                console.log(`PASS ${prefix} Connection failure handled`);

                // Simulate successful submission.
                networkFailure = false;
                responseCode = 200;
                responseBody = { ok: true };

                await button.click();

                await page.waitForURL("**/pages/thank-you.html");

                assert.equal(submissions, 4);

                console.log(`PASS ${prefix} Successful submission`);

                console.log(`PASS ${prefix} Thank-you redirect`);

                await page.close();
            }
        }

        console.log("\nALL FORM TESTS PASSED");
        console.log("No real submissions were sent.");

    } finally {
        await browser.close();
    }
}

main().catch(error => {
    console.error("FAIL:", error.message);
    process.exitCode = 1;
});
