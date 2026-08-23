/**
 * SurakshaNet — UI Rendering (Result Page)
 * Animates the risk gauge, renders red-flag cards, and handles report modal.
 */

document.addEventListener('DOMContentLoaded', () => {
    // Load result from session storage
    const resultJson = sessionStorage.getItem('surakshanet-result');
    if (!resultJson) {
        window.location.href = 'analyze.html';
        return;
    }

    const result = JSON.parse(resultJson);
    renderResult(result);

    // Report button
    const reportBtn = document.getElementById('report-btn');
    const reportModal = document.getElementById('report-modal');
    if (reportBtn && reportModal) {
        reportBtn.addEventListener('click', () => {
            reportModal.style.display = reportModal.style.display === 'none' ? 'block' : 'none';
        });
    }

    // Report consent checkboxes
    const confirmScam = document.getElementById('confirm-scam');
    const consentShare = document.getElementById('consent-share');
    const submitReportBtn = document.getElementById('submit-report-btn');

    if (confirmScam && consentShare && submitReportBtn) {
        const updateSubmitState = () => {
            submitReportBtn.disabled = !(confirmScam.checked && consentShare.checked);
        };
        confirmScam.addEventListener('change', updateSubmitState);
        consentShare.addEventListener('change', updateSubmitState);

        submitReportBtn.addEventListener('click', async () => {
            try {
                submitReportBtn.textContent = 'Submitting...';
                submitReportBtn.disabled = true;

                const reportResult = await submitReport(
                    result.request_id,
                    confirmScam.checked,
                    consentShare.checked
                );

                reportModal.innerHTML = `
                    <div class="glass-card" style="border-color: var(--risk-low); text-align: center; padding: 32px;">
                        <div style="font-size: 48px; margin-bottom: 12px;">✅</div>
                        <h3 style="font-family: var(--font-heading); margin-bottom: 8px;">Report Submitted</h3>
                        <p style="color: var(--text-secondary); font-size: 14px;">${reportResult.message}</p>
                    </div>
                `;
            } catch (error) {
                alert('Failed to submit report: ' + error.message);
                submitReportBtn.textContent = 'Submit Report';
                submitReportBtn.disabled = false;
            }
        });
    }
});


function renderResult(result) {
    // ---- Animate Risk Score ----
    const scoreNumber = document.getElementById('risk-score-number');
    const gaugeFill = document.getElementById('gauge-fill');
    const verdictEl = document.getElementById('risk-verdict');

    const score = result.risk_score || 0;
    const verdict = result.verdict || 'Low';
    const riskClass = getRiskClass(score);
    const riskColor = getRiskColor(score);

    // Animate counter
    animateCounter(scoreNumber, 0, score, 1200);

    // Animate gauge
    if (gaugeFill) {
        const totalLength = 283; // Circumference of the semicircle path
        const fillOffset = totalLength - (totalLength * score / 100);
        setTimeout(() => {
            gaugeFill.style.stroke = riskColor;
            gaugeFill.style.strokeDashoffset = fillOffset;
        }, 100);
    }

    // Set verdict
    if (verdictEl) {
        setTimeout(() => {
            verdictEl.textContent = verdict;
            verdictEl.className = `risk-verdict ${riskClass}-bg`;
        }, 800);
    }

    // Score number color
    if (scoreNumber) {
        setTimeout(() => {
            scoreNumber.classList.add(riskClass);
        }, 600);
    }

    // ---- Red Flags ----
    const flagsContainer = document.getElementById('red-flags-container');
    const flagsSection = document.getElementById('red-flags-section');

    if (result.red_flags && result.red_flags.length > 0 && flagsContainer) {
        flagsContainer.innerHTML = result.red_flags.map(flag => `
            <div class="red-flag-card">
                <div class="red-flag-icon">⚠️</div>
                <div class="red-flag-content">
                    <div class="red-flag-code">${flag.code.replace(/_/g, ' ')}</div>
                    <div class="red-flag-explanation">${flag.explanation}</div>
                    <div class="red-flag-confidence">Confidence: ${Math.round(flag.confidence * 100)}%</div>
                </div>
            </div>
        `).join('');
    } else if (flagsSection) {
        flagsSection.innerHTML = `
            <div style="text-align: center; padding: 32px; color: var(--text-secondary);">
                <div style="font-size: 48px; margin-bottom: 12px;">✅</div>
                <p>No significant red flags were found in this content.</p>
            </div>
        `;
    }

    // ---- Recommendation ----
    const recText = document.getElementById('recommendation-text');
    if (recText) {
        recText.textContent = result.action_text || 'No specific action required.';
    }

    // ---- Partial Analysis Warning ----
    const partialWarning = document.getElementById('partial-warning');
    if (partialWarning && result.is_partial) {
        partialWarning.style.display = 'block';
    }
}


function animateCounter(element, start, end, duration) {
    if (!element) return;
    const range = end - start;
    const startTime = performance.now();

    function step(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);

        // Ease out cubic
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = Math.round(start + range * eased);

        element.textContent = current;

        if (progress < 1) {
            requestAnimationFrame(step);
        }
    }

    requestAnimationFrame(step);
}


function getRiskColor(score) {
    if (score <= 25) return 'var(--risk-low)';
    if (score <= 50) return 'var(--risk-medium)';
    if (score <= 75) return 'var(--risk-high)';
    return 'var(--risk-critical)';
}
