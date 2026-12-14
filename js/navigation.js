
/* =========================================
   BODY OF CHRIST CHURCH
   Shared Navigation
   ========================================= */

document.addEventListener("DOMContentLoaded", () => {

    const header = document.querySelector(".site-header");
    const navigation = document.querySelector(".main-navigation");

    if (!header || !navigation) return;


    /* =====================================
       1. MOBILE MENU BUTTON
       ===================================== */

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

    menuToggle.setAttribute(
        "aria-controls",
        navigation.id
    );


    /* =====================================
       2. OPEN AND CLOSE MENU
       ===================================== */

    function setMenu(open) {

        navigation.classList.toggle("is-open", open);

        menuToggle.setAttribute(
            "aria-expanded",
            String(open)
        );

        menuToggle.setAttribute(
            "aria-label",
            open ? "Close navigation" : "Open navigation"
        );

        menuToggle.textContent = open ? "✕" : "☰";
    }

    setMenu(false);

    menuToggle.addEventListener("click", () => {

        const isOpen = navigation.classList.contains(
            "is-open"
        );

        setMenu(!isOpen);
    });


    /* =====================================
       3. CLOSE WHEN SELECTING A LINK
       ===================================== */

    const links = navigation.querySelectorAll("a");

    links.forEach(link => {

        link.addEventListener("click", () => {

            setMenu(false);

        });
    });


    /* =====================================
       4. CLOSE WHEN CLICKING OUTSIDE
       ===================================== */

    document.addEventListener("click", event => {

        if (!header.contains(event.target)) {
            setMenu(false);
        }

    });


    /* =====================================
       5. ESCAPE KEY SUPPORT
       ===================================== */

    document.addEventListener("keydown", event => {

        if (
            event.key === "Escape" &&
            navigation.classList.contains("is-open")
        ) {

            setMenu(false);

            menuToggle.focus();
        }

    });


    /* =====================================
       6. HIGHLIGHT CURRENT PAGE
       ===================================== */

    function normalizePath(path) {

        return path.replace(/\/index\.html$/, "/");

    }

    const currentPath = normalizePath(
        window.location.pathname
    );

    links.forEach(link => {

        const destination = new URL(
            link.href,
            window.location.href
        );

        const destinationPath = normalizePath(
            destination.pathname
        );

        if (
            destination.origin === window.location.origin &&
            destinationPath === currentPath &&
            !destination.hash
        ) {

            link.setAttribute("aria-current", "page");

        } else {

            link.removeAttribute("aria-current");

        }

    });

    window.addEventListener("resize", () => {

        const toggleStyle = window.getComputedStyle(
            menuToggle
        );

        if (toggleStyle.display === "none") {

            setMenu(false);

        }

    });

    document.documentElement.classList.add(
        "navigation-ready"
    );

});
