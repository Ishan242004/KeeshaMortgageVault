(function () {
    "use strict";

    // Hero EMI preset buttons (Quickly switch between popular mortgage rates)
    const heroCalc = document.querySelector("[data-hero-emi]");
    if (heroCalc) {
        const rateSlider = heroCalc.querySelector("[data-hero-input='rate']");
        const presetButtons = heroCalc.querySelectorAll("[data-hero-preset]");

        presetButtons.forEach(function (btn) {
            btn.addEventListener("click", function () {
                const rate = btn.getAttribute("data-rate");
                if (rateSlider && rate) {
                    rateSlider.value = rate;
                    rateSlider.dispatchEvent(new Event("input", { bubbles: true }));
                }
                presetButtons.forEach(function (other) {
                    other.classList.toggle("is-active", other === btn);
                });
            });
        });

        if (rateSlider) {
            rateSlider.addEventListener("input", function () {
                const currentRate = parseFloat(rateSlider.value).toFixed(2);
                presetButtons.forEach(function (btn) {
                    btn.classList.toggle("is-active", btn.getAttribute("data-rate") === currentRate);
                });
            });
        }
    }

    // Smooth scroll reveal for homepage sections & cards
    const revealItems = document.querySelectorAll("[data-reveal]");
    if (revealItems.length > 0) {
        if (!("IntersectionObserver" in window) || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
            revealItems.forEach(function (el) {
                el.classList.add("is-visible");
            });
            return;
        }

        revealItems.forEach(function (el) {
            el.classList.add("js-reveal");
        });

        const observer = new IntersectionObserver(
            function (entries, obs) {
                entries.forEach(function (entry) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        obs.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12 }
        );

        revealItems.forEach(function (el) {
            observer.observe(el);
        });
    }
})();
