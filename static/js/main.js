(function () {
    "use strict";

    // Mobile navigation drawer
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

    // Close header account dropdown on outside click or Escape
    const accountMenu = document.querySelector("[data-account-menu]");
    if (accountMenu) {
        document.addEventListener("click", function (event) {
            if (accountMenu.open && !accountMenu.contains(event.target)) {
                accountMenu.open = false;
            }
        });
        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape" && accountMenu.open) {
                accountMenu.open = false;
            }
        });
    }

    // Dismissible alerts
    document.querySelectorAll("[data-dismiss-message]").forEach(function (button) {
        button.addEventListener("click", function () {
            const item = button.closest(".message");
            if (item) {
                item.remove();
            }
        });
    });

    // Password show/hide toggles on auth forms
    document.querySelectorAll("input[type='password']").forEach(function (input) {
        if (!input.parentElement || input.parentElement.classList.contains("password-field-wrap")) {
            return;
        }
        const wrapper = document.createElement("div");
        wrapper.className = "password-field-wrap";
        input.parentNode.insertBefore(wrapper, input);
        wrapper.appendChild(input);

        const toggleBtn = document.createElement("button");
        toggleBtn.type = "button";
        toggleBtn.className = "password-toggle-btn";
        toggleBtn.textContent = "Show";
        toggleBtn.setAttribute("aria-label", "Toggle password visibility");
        toggleBtn.addEventListener("click", function () {
            const show = input.type === "password";
            input.type = show ? "text" : "password";
            toggleBtn.textContent = show ? "Hide" : "Show";
        });
        wrapper.appendChild(toggleBtn);
    });

    // Document upload client-side preview & size/extension feedback
    document.querySelectorAll("input[type='file']").forEach(function (fileInput) {
        const preview = document.createElement("div");
        preview.className = "file-preview-pill";
        fileInput.insertAdjacentElement("afterend", preview);

        fileInput.addEventListener("change", function () {
            const file = fileInput.files && fileInput.files[0];
            if (!file) {
                preview.className = "file-preview-pill";
                preview.textContent = "";
                return;
            }
            const ext = file.name.includes(".") ? "." + file.name.split(".").pop().toLowerCase() : "";
            const allowed = [".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"];
            const sizeMb = file.size / (1024 * 1024);
            const sizeText = sizeMb >= 1 ? sizeMb.toFixed(2) + " MB" : Math.max(1, Math.round(file.size / 1024)) + " KB";

            if (!allowed.includes(ext)) {
                preview.className = "file-preview-pill is-visible is-invalid";
                preview.textContent = file.name + " (" + sizeText + ") - Unsupported file type.";
            } else if (file.size > 5 * 1024 * 1024) {
                preview.className = "file-preview-pill is-visible is-invalid";
                preview.textContent = file.name + " (" + sizeText + ") - Exceeds 5 MB limit.";
            } else {
                preview.className = "file-preview-pill is-visible";
                preview.textContent = "Selected: " + file.name + " (" + sizeText + ")";
            }
        });
    });

    // Confirmation dialog on destructive form actions
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            const msg = form.getAttribute("data-confirm");
            if (msg && !window.confirm(msg)) {
                event.preventDefault();
            }
        });
    });

    function formatCurrency(val) {
        return "$" + Number(val).toLocaleString("en-US", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });
    }

    function computeEmiStats(principal, annualRate, years) {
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

        return {
            monthlyEmi: monthlyEmi,
            totalInterest: totalInterest,
            totalPayable: totalPayable,
            principalPct: principalPct,
            interestPct: interestPct
        };
    }

    // Homepage Hero Quick EMI Estimator
    const heroCalc = document.querySelector("[data-hero-emi]");
    if (heroCalc) {
        const hAmt = heroCalc.querySelector("[data-hero-input='amount']");
        const hRate = heroCalc.querySelector("[data-hero-input='rate']");
        const hTenure = heroCalc.querySelector("[data-hero-input='tenure']");

        const hAmtLabel = heroCalc.querySelector("[data-hero-label='amount']");
        const hRateLabel = heroCalc.querySelector("[data-hero-label='rate']");
        const hTenureLabel = heroCalc.querySelector("[data-hero-label='tenure']");

        const hOutEmi = heroCalc.querySelector("[data-hero-output='monthly']");
        const hOutInterest = heroCalc.querySelector("[data-hero-output='interest']");
        const hOutTotal = heroCalc.querySelector("[data-hero-output='total']");
        const hFullLink = heroCalc.querySelector("[data-hero-apply]");

        const updateHeroEmi = function () {
            const p = parseFloat(hAmt.value);
            const r = parseFloat(hRate.value);
            const y = parseInt(hTenure.value, 10);
            if (isNaN(p) || isNaN(r) || isNaN(y) || p <= 0 || y <= 0) {
                return;
            }
            const res = computeEmiStats(p, r, y);
            if (hAmtLabel) hAmtLabel.textContent = "$" + p.toLocaleString("en-US");
            if (hRateLabel) hRateLabel.textContent = r.toFixed(2) + "%";
            if (hTenureLabel) hTenureLabel.textContent = y + (y === 1 ? " year" : " years");
            if (hOutEmi) hOutEmi.textContent = formatCurrency(res.monthlyEmi);
            if (hOutInterest) hOutInterest.textContent = formatCurrency(res.totalInterest);
            if (hOutTotal) hOutTotal.textContent = formatCurrency(res.totalPayable);
            if (hFullLink && hFullLink.dataset.baseHref) {
                const qs = new URLSearchParams({
                    amount: p.toFixed(2),
                    tenure: String(y)
                });
                hFullLink.href = hFullLink.dataset.baseHref + "?" + qs.toString();
            }
        };

        [hAmt, hRate, hTenure].forEach(function (el) {
            if (el) el.addEventListener("input", updateHeroEmi);
        });
        updateHeroEmi();
    }

    // Full Interactive EMI Calculator (/mortgages/calculator/)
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
    const donutCenter = calcRoot.querySelector("[data-donut-center]");
    const donutPrincipalArc = calcRoot.querySelector("[data-donut-principal]");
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

    const DONUT_CIRCUMFERENCE = 2 * Math.PI * 52; // r=52 -> ~326.73

    function recalculate() {
        const principal = parseFloat(amountInput.value);
        const annualRate = parseFloat(rateInput.value);
        const years = parseInt(tenureInput.value, 10);

        if (isNaN(principal) || principal <= 0 || isNaN(annualRate) || annualRate < 0 || isNaN(years) || years <= 0) {
            return;
        }

        const res = computeEmiStats(principal, annualRate, years);

        if (outEmi) outEmi.textContent = formatCurrency(res.monthlyEmi);
        if (outPrincipal) outPrincipal.textContent = formatCurrency(principal);
        if (outInterest) outInterest.textContent = formatCurrency(res.totalInterest);
        if (outTotal) outTotal.textContent = formatCurrency(res.totalPayable);
        if (outPrincipalPct) outPrincipalPct.textContent = res.principalPct.toFixed(1) + "% Principal";
        if (outInterestPct) outInterestPct.textContent = res.interestPct.toFixed(1) + "% Interest";
        if (donutCenter) donutCenter.textContent = res.principalPct.toFixed(0) + "%";
        if (barPrincipal) barPrincipal.style.width = res.principalPct.toFixed(1) + "%";
        if (barInterest) barInterest.style.width = res.interestPct.toFixed(1) + "%";

        if (donutPrincipalArc) {
            const pLen = (res.principalPct / 100) * DONUT_CIRCUMFERENCE;
            donutPrincipalArc.setAttribute("stroke-dasharray", pLen.toFixed(2) + " " + DONUT_CIRCUMFERENCE.toFixed(2));
        }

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
