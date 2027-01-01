(function () {
    "use strict";

    // Hero EMI preset buttons populated dynamically from database LoanOptions
    const heroCalc = document.querySelector("[data-hero-emi]");
    if (heroCalc) {
        const amountInput = heroCalc.querySelector("[data-hero-input='amount']");
        const rateInput = heroCalc.querySelector("[data-hero-input='rate']");
        const tenureInput = heroCalc.querySelector("[data-hero-input='tenure']");
        const presetButtons = heroCalc.querySelectorAll("[data-hero-preset]");

        presetButtons.forEach(function (btn) {
            btn.addEventListener("click", function () {
                const rate = btn.getAttribute("data-rate");
                const amount = btn.getAttribute("data-amount");
                const tenure = btn.getAttribute("data-tenure");
                if (rateInput && rate) {
                    rateInput.value = rate;
                }
                if (amountInput && amount && !amountInput.value) {
                    amountInput.value = amount;
                }
                if (tenureInput && tenure && !tenureInput.value) {
                    tenureInput.value = tenure;
                }
                if (rateInput) {
                    rateInput.dispatchEvent(new Event("input", { bubbles: true }));
                }
                presetButtons.forEach(function (other) {
                    other.classList.toggle("is-active", other === btn);
                });
            });
        });

        if (rateInput) {
            rateInput.addEventListener("input", function () {
                const currentRate = parseFloat(rateInput.value);
                presetButtons.forEach(function (btn) {
                    const btnRate = parseFloat(btn.getAttribute("data-rate"));
                    btn.classList.toggle("is-active", !isNaN(currentRate) && btnRate === currentRate);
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
