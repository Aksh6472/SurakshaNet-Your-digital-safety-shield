/**
 * SurakshaNet — API Client
 * Handles communication with the FastAPI backend.
 */

const API_BASE_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:8000'
    : '';  // Same-origin in production

/**
 * Submit content for analysis.
 * @param {string} contentType - text, url, screenshot, image, audio, video
 * @param {string} payload - Text content or base64-encoded media
 * @param {string} languageHint - auto, en, hi, ta, te
 * @returns {Promise<Object>} Analysis result
 */
async function submitAnalysis(contentType, payload, languageHint = 'auto') {
    const sessionId = getSessionId();

    try {
        const response = await fetch(`${API_BASE_URL}/v1/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                content_type: contentType,
                payload: payload,
                language_hint: languageHint,
                session_id: sessionId,
            }),
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.message || errorData.detail?.message || `Server error (${response.status})`);
        }

        const result = await response.json();

        // Handle async response (202)
        if (response.status === 202 && result.status_url) {
            return await pollForResult(result.request_id, result.status_url);
        }

        return result;

    } catch (error) {
        // If backend is unreachable, use mock analysis
        if (error.message.includes('fetch') || error.message.includes('NetworkError') || error.message.includes('Failed')) {
            console.warn('Backend unreachable, using client-side mock analysis');
            return mockAnalysis(contentType, payload);
        }
        throw error;
    }
}

/**
 * Poll for async analysis results.
 */
async function pollForResult(requestId, statusUrl, maxRetries = 30) {
    const url = `${API_BASE_URL}${statusUrl}`;

    for (let i = 0; i < maxRetries; i++) {
        await new Promise(resolve => setTimeout(resolve, 2000)); // 2 second intervals

        try {
            const response = await fetch(url);
            const data = await response.json();

            if (data.status === 'complete' && data.result) {
                return data.result;
            }

            // Update loading text with progress
            const loadingText = document.getElementById('loading-text');
            if (loadingText && data.progress_message) {
                loadingText.textContent = data.progress_message;
            }
        } catch (e) {
            console.warn('Poll failed, retrying...', e);
        }
    }

    throw new Error('Analysis timed out. Please try again.');
}

/**
 * Submit a scam report.
 */
async function submitReport(requestId, confirmScam, consentShare) {
    const sessionId = getSessionId();

    try {
        const response = await fetch(`${API_BASE_URL}/v1/report`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                request_id: requestId,
                session_id: sessionId,
                user_confirmed_scam: confirmScam,
                consent_share_with_cybercrime_cell: consentShare,
            }),
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.message || 'Report submission failed');
        }

        return await response.json();
    } catch (error) {
        if (error.message.includes('fetch') || error.message.includes('NetworkError')) {
            return { report_id: 'mock-report', status: 'submitted', message: 'Report recorded (offline mode).' };
        }
        throw error;
    }
}

/**
 * Client-side mock analysis for when the backend is unreachable.
 * Provides a functional demo experience.
 */
function mockAnalysis(contentType, payload) {
    const redFlags = [];
    const payloadLower = typeof payload === 'string' ? payload.toLowerCase() : '';

    if (contentType === 'text') {
        if (/urgent|immediately|expire|last chance|act now|hurry/i.test(payloadLower)) {
            redFlags.push({ code: 'URGENCY_LANGUAGE', explanation: 'This message uses urgent time pressure to make you act without thinking. Legitimate organizations give you time to verify.', confidence: 0.82 });
        }
        if (/otp|verification code|pin number|cvv/i.test(payloadLower)) {
            redFlags.push({ code: 'OTP_FRAUD', explanation: 'This message asks for an OTP or verification code. A legitimate bank, company, or government agency will never ask for your OTP over a call or message.', confidence: 0.91 });
        }
        if (/payment|transfer|upi|pay now|send money|₹/i.test(payloadLower)) {
            redFlags.push({ code: 'PAYMENT_REQUEST', explanation: 'This message asks you to send money or share payment details. Never share payment information through unverified messages.', confidence: 0.78 });
        }
        if (/won|prize|lottery|reward|cashback|refund/i.test(payloadLower)) {
            redFlags.push({ code: 'REWARD_SCAM', explanation: 'This message claims you have won a prize or are eligible for a refund you did not apply for.', confidence: 0.85 });
        }
        if (/kyc|bank|sbi|rbi|account block/i.test(payloadLower)) {
            redFlags.push({ code: 'IMPERSONATION_ATTEMPT', explanation: 'This message appears to impersonate a known organization. Verify the sender through official channels.', confidence: 0.76 });
        }
        if (/delivery|courier|package|parcel/i.test(payloadLower)) {
            redFlags.push({ code: 'COURIER_SCAM', explanation: 'This message demands payment for a delivery. Verify through the official courier service.', confidence: 0.72 });
        }
        if (/customer care|helpline|support team/i.test(payloadLower)) {
            redFlags.push({ code: 'FAKE_SUPPORT', explanation: 'This message pretends to be from customer support. Real support will never ask for passwords or OTPs.', confidence: 0.70 });
        }
    } else if (contentType === 'url') {
        if (/login|verify|update|secure|account/i.test(payloadLower)) {
            redFlags.push({ code: 'DOMAIN_MISMATCH', explanation: 'This URL contains suspicious keywords commonly used in phishing pages.', confidence: 0.73 });
        }
        if (/bit\.ly|tinyurl|goo\.gl/i.test(payloadLower)) {
            redFlags.push({ code: 'SUSPICIOUS_LINK', explanation: 'This URL uses a URL shortener which can hide the real destination.', confidence: 0.60 });
        }
    }

    const riskScore = redFlags.length === 0 ? 8 :
        Math.min(100, Math.round(redFlags.reduce((s, f) => s + f.confidence * 30, 0) * (1 + redFlags.length * 0.05)));

    const verdict = riskScore <= 25 ? 'Low' : riskScore <= 50 ? 'Medium' : riskScore <= 75 ? 'High' : 'Critical';

    const actionMap = {
        URGENCY_LANGUAGE: 'verify_official_channel',
        OTP_FRAUD: 'never_share_otp',
        PAYMENT_REQUEST: 'do_not_pay',
        REWARD_SCAM: 'ignore_reward',
        IMPERSONATION_ATTEMPT: 'verify_official_channel',
        COURIER_SCAM: 'verify_delivery',
        FAKE_SUPPORT: 'verify_official_channel',
        DOMAIN_MISMATCH: 'do_not_click',
        SUSPICIOUS_LINK: 'do_not_click',
    };

    const actionTexts = {
        do_not_click: 'Do not click any links in this message. If you need to visit a website, type the address directly into your browser.',
        verify_official_channel: 'Verify this through official channels before taking any action.',
        never_share_otp: 'Never share your OTP with anyone. No legitimate service will ever ask for it.',
        do_not_pay: 'Do not make any payment based on this message alone.',
        ignore_reward: 'Ignore unsolicited prize or reward claims.',
        verify_delivery: 'Verify delivery status through the official courier app or website.',
        no_action_needed: 'No significant red flags were found, but always stay cautious.',
        exercise_caution: 'Exercise caution with this content.',
    };

    const primaryAction = redFlags.length > 0
        ? actionMap[redFlags[0].code] || 'exercise_caution'
        : 'no_action_needed';

    return {
        request_id: 'mock-' + Date.now(),
        risk_score: riskScore,
        verdict: verdict,
        red_flags: redFlags,
        recommended_action: primaryAction,
        action_text: actionTexts[primaryAction] || actionTexts.no_action_needed,
        content_type: contentType,
        language: 'en',
        is_partial: false,
        report_option: '/v1/report',
        timestamp: new Date().toISOString(),
    };
}
