document.addEventListener("DOMContentLoaded", () => {
    const supportedLanguages = ["en", "fr", "sw"];
    const defaultLanguage = "en";

    const script = document.querySelector(
        'script[src*="language.js"]'
    );

    const translationPath = new URL(
        "../data/translations/",
        script.src
    );


    let currentLanguage = defaultLanguage;
    let activeTranslations = {};
    let requestId = 0;

    window.churchI18n = {
        get language() {
            return currentLanguage;
        },

        t(key, fallback = key) {
            const text = getTranslation(activeTranslations, key);
            return typeof text === "string" ? text : fallback;
        }
    };


    function getTranslation(translations, key) {
        return key.split(".").reduce(
            (value, part) => value?.[part],
            translations
        );
    }

    async function setLanguage(language) {
        const currentRequest = ++requestId;
        if (!supportedLanguages.includes(language)) {
            language = defaultLanguage;
        }

        try {
            const url = new URL(
                `${language}.json`,
                translationPath
            );

            const response = await fetch(url, { cache: "no-store" });

            if (!response.ok) {
                throw new Error(
                    `Unable to load ${language} translations`
                );
            }

            const translations = await response.json();

            if (currentRequest !== requestId) return;

            activeTranslations = translations;

            document.querySelectorAll("[data-i18n]")
                .forEach(element => {
                    const key = element.dataset.i18n;
                    const text = getTranslation(
                        translations,
                        key
                    );

                    if (typeof text === "string") {
                        element.textContent = text;
                    }
                });


            // Translate accessibility attributes.
            const attributes = [
                "alt",
                "aria-label",
                "placeholder",
                "title"
            ];

            attributes.forEach(attribute => {
                const marker = `data-i18n-${attribute}`;

                document.querySelectorAll(`[${marker}]`)
                    .forEach(element => {
                        const key = element.getAttribute(marker);

                        const text = getTranslation(
                            translations,
                            key
                        );

                        if (typeof text === "string") {
                            element.setAttribute(attribute, text);
                        }
                    });
            });

            currentLanguage = language;

            document.documentElement.lang = language;

            document.dispatchEvent(
                new CustomEvent("church-language-changed", {
                    detail: { language }
                })
            );


            localStorage.setItem(
                "churchLanguage",
                language
            );

            const selector = document.getElementById(
                "language-selector"
            );

            if (selector) {
                selector.value = language;
            }

            console.info(`Language changed to: ${language}`);

        } catch (error) {
            console.error("Translation error:", error);
        }
    }

    const selector = document.getElementById(
        "language-selector"
    );

    if (selector) {
        selector.addEventListener("change", event => {
            setLanguage(event.target.value);
        });
    }

    const savedLanguage = localStorage.getItem(
        "churchLanguage"
    );

    setLanguage(savedLanguage || defaultLanguage);
});
