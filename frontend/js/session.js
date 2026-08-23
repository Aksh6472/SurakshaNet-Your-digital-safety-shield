/**
 * SurakshaNet — Session Management (Client-Side)
 * Manages anonymous session tokens in localStorage.
 */

function getSessionId() {
    let sessionId = localStorage.getItem('surakshanet-session-id');
    if (!sessionId) {
        sessionId = 'session-' + crypto.randomUUID();
        localStorage.setItem('surakshanet-session-id', sessionId);
    }
    return sessionId;
}

function clearSession() {
    localStorage.removeItem('surakshanet-session-id');
    localStorage.removeItem('surakshanet-history');
}
