/* =========================================
   BODY OF CHRIST CHURCH
   Shared Navigation
   ========================================= */

document.addEventListener("DOMContentLoaded", () => {

    const header = document.querySelector(".site-header");
    const navigation = document.querySelector(".main-navigation");

    if (!header || !navigation) return;

    const dropdowns = navigation.querySelectorAll(".nav-dropdown");

    let menuToggle = header.querySelector(
        ".menu-toggle, .mobile-menu-toggle, .nav-toggle"
    );

    navigation.id = navigation.id || "main-navigation";

    if (!menuToggle) {
        menuToggle = document.createElement("button");
        menuToggle.type = "button";
        menuToggle.className = "menu-toggle";

        navigation.before(menuToggle);
    }

    menuToggle.setAttribute("aria-controls", navigation.id);


    /* Dropdown controls */

    function setDropdown(dropdown, open) {

        dropdown.classList.toggle("is-open", open);

        const button = dropdown.querySelector(".nav-dropdown-toggle");

        button.setAttribute("aria-expanded", String(open));
    }

    function closeDropdowns(except = null) {

        dropdowns.forEach(dropdown => {

            if (dropdown !== except) {
                setDropdown(dropdown, false);
            }

        });
    }

    dropdowns.forEach(dropdown => {

        const button = dropdown.querySelector(".nav-dropdown-toggle");

        setDropdown(dropdown, false);

        button.addEventListener("click", () => {

            const open = dropdown.classList.contains("is-open");

            closeDropdowns(dropdown);
            setDropdown(dropdown, !open);

        });

    });


    /* Mobile menu */

    function updateMenuLabel(open) {
        const key = open ? "shared_ui.close_navigation" : "shared_ui.open_navigation";
        const fallback = open ? "Close navigation" : "Open navigation";
        menuToggle.setAttribute("aria-label", window.churchI18n?.t(key, fallback) ?? fallback);
    }

    document.addEventListener("church-language-changed", () => {
        updateMenuLabel(navigation.classList.contains("is-open"));
    });

    function setMenu(open) {

        navigation.classList.toggle("is-open", open);

        menuToggle.setAttribute("aria-expanded", String(open));

        updateMenuLabel(open);

        menuToggle.textContent = open ? "✕" : "☰";

        if (!open) {
            closeDropdowns();
        }
    }

    setMenu(false);

    menuToggle.addEventListener("click", () => {

        setMenu(!navigation.classList.contains("is-open"));

    });


    /* Close after selecting a link */

    const links = navigation.querySelectorAll("a");

    links.forEach(link => {

        link.addEventListener("click", () => {
            setMenu(false);
        });

    });


    /* Outside click */

    document.addEventListener("click", event => {

        if (!header.contains(event.target)) {
            setMenu(false);
        } else if (!event.target.closest(".nav-dropdown")) {
            closeDropdowns();
        }

    });


    /* Keyboard accessibility */

    document.addEventListener("keydown", event => {

        if (event.key !== "Escape") return;

        const openDropdown = navigation.querySelector(
            ".nav-dropdown.is-open"
        );

        if (openDropdown) {

            setDropdown(openDropdown, false);

            openDropdown.querySelector(
                ".nav-dropdown-toggle"
            ).focus();

        } else if (navigation.classList.contains("is-open")) {

            setMenu(false);
            menuToggle.focus();

        }

    });


    /* Highlight current page */

    function normalizePath(path) {
        return path.replace(/\/index\.html$/, "/");
    }

    const currentPath = normalizePath(window.location.pathname);

    links.forEach(link => {

        const destination = new URL(link.href, window.location.href);

        const isCurrent = (
            destination.origin === window.location.origin &&
            normalizePath(destination.pathname) === currentPath &&
            !destination.hash
        );

        if (isCurrent) {

            link.setAttribute("aria-current", "page");

            const dropdown = link.closest(".nav-dropdown");

            if (dropdown) {
                dropdown.classList.add("has-current-page");
            }

        } else {

            link.removeAttribute("aria-current");

        }

    });


    /* Reset when switching screen sizes */

    let previousMobile = (
        window.getComputedStyle(menuToggle).display !== "none"
    );

    window.addEventListener("resize", () => {

        const mobile = (
            window.getComputedStyle(menuToggle).display !== "none"
        );

        if (mobile !== previousMobile) {

            setMenu(false);
            previousMobile = mobile;

        }

    });

    document.documentElement.classList.add("navigation-ready");
    document.documentElement.classList.add("navigation-initialized");

});
