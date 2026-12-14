
/* =========================================
   BODY OF CHRIST CHURCH
   Homepage Image Slideshow
   ========================================= */

document.addEventListener("DOMContentLoaded", () => {

    const gallery = document.querySelector(".hero-images");

    if (!gallery) return;

    const hero = gallery.closest(
        ".hero, .hero-section, .home-hero"
    ) || gallery.closest("section");

    if (!hero) return;

    const slides = Array.from(gallery.children).filter(
        element =>
            element.matches("img") ||
            element.querySelector("img")
    );

    if (!slides.length) return;

    const interval = 5000;

    let currentIndex = 0;
    let timer = null;

    hero.classList.add("hero-slideshow");

    slides.forEach(slide => {
        slide.classList.add("hero-slide");
    });

    function showSlide(index) {

        currentIndex = (
            index + slides.length
        ) % slides.length;

        slides.forEach((slide, position) => {

            const active = position === currentIndex;

            slide.classList.toggle("is-active", active);

            slide.setAttribute(
                "aria-hidden",
                String(!active)
            );
        });
    }

    function nextSlide() {
        showSlide(currentIndex + 1);
    }

    function stopSlideshow() {
        clearInterval(timer);
        timer = null;
    }

    function startSlideshow() {
        stopSlideshow();

        if (slides.length > 1) {
            timer = setInterval(nextSlide, interval);
        }
    }

    showSlide(0);

    if (slides.length < 2) return;

    // Create slideshow controls.

    const controls = document.createElement("div");
    controls.className = "slideshow-controls";

    const pauseButton = document.createElement("button");
    pauseButton.type = "button";
    pauseButton.textContent = "Pause";

    const nextButton = document.createElement("button");
    nextButton.type = "button";
    nextButton.textContent = "Next";

    controls.append(pauseButton, nextButton);
    hero.appendChild(controls);

    pauseButton.addEventListener("click", () => {

        if (timer !== null) {
            stopSlideshow();
            pauseButton.textContent = "Play";
        } else {
            startSlideshow();
            pauseButton.textContent = "Pause";
        }
    });

    nextButton.addEventListener("click", nextSlide);

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    if (!reducedMotion.matches) {
        startSlideshow();
    } else {
        pauseButton.textContent = "Play";
    }

});
