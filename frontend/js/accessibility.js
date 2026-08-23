/**
 * SurakshaNet — Accessibility & Voice Playback
 * TTS verdict playback and accessibility mode features.
 */

document.addEventListener('DOMContentLoaded', () => {
    const voiceBtn = document.getElementById('voice-btn');
    if (voiceBtn) {
        voiceBtn.addEventListener('click', () => {
            const resultJson = sessionStorage.getItem('surakshanet-result');
            if (!resultJson) return;

            const result = JSON.parse(resultJson);
            speakVerdict(result, voiceBtn);
        });
    }

    // Auto-play verdict in accessibility mode
    const isAccessible = localStorage.getItem('surakshanet-accessibility') === 'true';
    if (isAccessible && sessionStorage.getItem('surakshanet-result')) {
        setTimeout(() => {
            const result = JSON.parse(sessionStorage.getItem('surakshanet-result'));
            speakVerdict(result, document.getElementById('voice-btn'));
        }, 2000);
    }
});


function speakVerdict(result, button) {
    if (!('speechSynthesis' in window)) {
        alert('Voice playback is not supported in this browser.');
        return;
    }

    // Cancel any ongoing speech
    speechSynthesis.cancel();

    const score = result.risk_score || 0;
    const verdict = result.verdict || 'Unknown';
    const actionText = result.action_text || 'No specific action required.';

    // Build speech text
    let speechText = `Analysis result. Risk score: ${score} out of 100. Verdict: ${verdict}. `;

    if (result.red_flags && result.red_flags.length > 0) {
        speechText += `${result.red_flags.length} red flag${result.red_flags.length > 1 ? 's' : ''} found. `;
        result.red_flags.forEach((flag, i) => {
            speechText += `Red flag ${i + 1}: ${flag.explanation}. `;
        });
    } else {
        speechText += 'No significant red flags were found. ';
    }

    speechText += `Recommended action: ${actionText}`;

    const utterance = new SpeechSynthesisUtterance(speechText);

    // Try to use an Indian English voice if available
    const voices = speechSynthesis.getVoices();
    const indianVoice = voices.find(v =>
        v.lang.includes('en-IN') || v.lang.includes('hi-IN')
    );
    if (indianVoice) {
        utterance.voice = indianVoice;
    }

    utterance.rate = 0.9;
    utterance.pitch = 1;

    if (button) {
        button.classList.add('playing');
        button.textContent = '🔊 Playing...';

        utterance.onend = () => {
            button.classList.remove('playing');
            button.textContent = '🔊 Listen to Verdict';
        };
    }

    speechSynthesis.speak(utterance);
}
