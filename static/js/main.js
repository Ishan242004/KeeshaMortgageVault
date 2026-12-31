(function () {
    "use strict";

    // Mobile navigation toggle
    const navToggle = document.querySelector("[data-nav-toggle]");
    const siteNav = document.querySelector("[data-site-nav]");
    if (navToggle && siteNav) {
        navToggle.addEventListener("click", function () {
            const expanded = navToggle.getAttribute("aria-expanded") === "true";
            navToggle.setAttribute("aria-expanded", String(!expanded));
            siteNav.classList.toggle("is-open", !expanded);
        });

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape" && siteNav.classList.contains("is-open")) {
                navToggle.setAttribute("aria-expanded", "false");
                siteNav.classList.remove("is-open");
                navToggle.focus();
            }
        });
    }

    // Dismissible flash alerts
    document.querySelectorAll("[data-dismiss-message]").forEach(function (button) {
        button.addEventListener("click", function () {
            const item = button.closest(".message");
            if (item) {
                item.remove();
            }
        });
    });

    // Interactive EMI calculator (syncs range sliders, loan presets, and summary cards)
    const calcRoot = document.querySelector("[data-emi-calculator]");
    if (!calcRoot) {
        return;
    }

    const loanSelect = calcRoot.querySelector("#id_loan_option");
    const amountInput = calcRoot.querySelector("#id_loan_amount");
    const rateInput = calcRoot.querySelector("#id_annual_interest_rate");
    const tenureInput = calcRoot.querySelector("#id_tenure_years");

    const amountSlider = calcRoot.querySelector("[data-slider-for='amount']");
    const rateSlider = calcRoot.querySelector("[data-slider-for='rate']");
    const tenureSlider = calcRoot.querySelector("[data-slider-for='tenure']");

    const outEmi = calcRoot.querySelector("[data-emi-output='monthly']");
    const outPrincipal = calcRoot.querySelector("[data-emi-output='principal']");
    const outInterest = calcRoot.querySelector("[data-emi-output='interest']");
    const outTotal = calcRoot.querySelector("[data-emi-output='total']");
    const outPrincipalPct = calcRoot.querySelector("[data-emi-output='principal-pct']");
    const outInterestPct = calcRoot.querySelector("[data-emi-output='interest-pct']");
    const barPrincipal = calcRoot.querySelector("[data-bar='principal']");
    const barInterest = calcRoot.querySelector("[data-bar='interest']");
    const requestCta = calcRoot.querySelector("[data-apply-link]");

    let presets = {};
    const presetEl = document.getElementById("loan-presets");
    if (presetEl) {
        try {
            presets = JSON.parse(presetEl.textContent || "{}");
        } catch (err) {
            presets = {};
        }
    }

    function formatCurrency(val) {
        return "$" + Number(val).toLocaleString("en-US", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });
    }

    function recalculate() {
        const principal = parseFloat(amountInput.value);
        const annualRate = parseFloat(rateInput.value);
        const years = parseInt(tenureInput.value, 10);

        if (isNaN(principal) || principal <= 0 || isNaN(annualRate) || annualRate < 0 || isNaN(years) || years <= 0) {
            return;
        }

        const months = years * 12;
        const monthlyRate = annualRate / 1200;
        let monthlyEmi = 0;

        if (monthlyRate === 0) {
            monthlyEmi = principal / months;
        } else {
            const factor = Math.pow(1 + monthlyRate, months);
            monthlyEmi = (principal * monthlyRate * factor) / (factor - 1);
        }

        const totalPayable = monthlyEmi * months;
        const totalInterest = Math.max(0, totalPayable - principal);
        const principalPct = totalPayable > 0 ? (principal / totalPayable) * 100 : 100;
        const interestPct = Math.max(0, 100 - principalPct);

        if (outEmi) outEmi.textContent = formatCurrency(monthlyEmi);
        if (outPrincipal) outPrincipal.textContent = formatCurrency(principal);
        if (outInterest) outInterest.textContent = formatCurrency(totalInterest);
        if (outTotal) outTotal.textContent = formatCurrency(totalPayable);
        if (outPrincipalPct) outPrincipalPct.textContent = principalPct.toFixed(1) + "% Principal";
        if (outInterestPct) outInterestPct.textContent = interestPct.toFixed(1) + "% Interest";
        if (barPrincipal) barPrincipal.style.width = principalPct.toFixed(1) + "%";
        if (barInterest) barInterest.style.width = interestPct.toFixed(1) + "%";

        if (requestCta && requestCta.dataset.baseHref) {
            const params = new URLSearchParams();
            const selectedId = loanSelect ? loanSelect.value : "";
            if (selectedId && presets[selectedId]) {
                params.set("loan", presets[selectedId].slug);
            }
            params.set("amount", principal.toFixed(2));
            params.set("tenure", String(years));
            requestCta.href = requestCta.dataset.baseHref + "?" + params.toString();
        }
    }

    function bindSync(input, slider) {
        if (!input || !slider) return;
        slider.value = input.value || slider.value;
        slider.addEventListener("input", function () {
            input.value = slider.value;
            recalculate();
        });
        input.addEventListener("input", function () {
            const val = parseFloat(input.value);
            if (!isNaN(val)) {
                slider.value = String(val);
            }
            recalculate();
        });
    }

    bindSync(amountInput, amountSlider);
    bindSync(rateInput, rateSlider);
    bindSync(tenureInput, tenureSlider);

    if (loanSelect) {
        loanSelect.addEventListener("change", function () {
            const preset = presets[loanSelect.value];
            if (preset) {
                rateInput.value = preset.rate;
                if (rateSlider) rateSlider.value = preset.rate;

                const currentAmt = parseFloat(amountInput.value) || 0;
                const minAmt = parseFloat(preset.min_amount);
                const maxAmt = parseFloat(preset.max_amount);
                if (currentAmt < minAmt) {
                    amountInput.value = minAmt;
                    if (amountSlider) amountSlider.value = String(minAmt);
                } else if (currentAmt > maxAmt) {
                    amountInput.value = maxAmt;
                    if (amountSlider) amountSlider.value = String(maxAmt);
                }

                const currentTenure = parseInt(tenureInput.value, 10) || 0;
                if (currentTenure < preset.min_tenure) {
                    tenureInput.value = preset.min_tenure;
                    if (tenureSlider) tenureSlider.value = String(preset.min_tenure);
                } else if (currentTenure > preset.max_tenure) {
                    tenureInput.value = preset.max_tenure;
                    if (tenureSlider) tenureSlider.value = String(preset.max_tenure);
                }
            }
            recalculate();
        });
    }

    recalculate();
})();
