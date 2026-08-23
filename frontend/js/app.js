/**
 * SurakshaNet — Main Application Logic
 * Handles content type selection, input routing, file uploads, and form submission.
 */

document.addEventListener('DOMContentLoaded', () => {
    // ---- Accessibility Toggle ----
    const accessibilityToggle = document.getElementById('accessibility-toggle');
    if (accessibilityToggle) {
        const isAccessible = localStorage.getItem('surakshanet-accessibility') === 'true';
        if (isAccessible) document.body.classList.add('accessibility-mode');

        accessibilityToggle.addEventListener('click', () => {
            document.body.classList.toggle('accessibility-mode');
            localStorage.setItem(
                'surakshanet-accessibility',
                document.body.classList.contains('accessibility-mode')
            );
        });
    }

    // ---- Content Type Selector ----
    const typeOptions = document.querySelectorAll('.type-option');
    const inputAreas = document.querySelectorAll('.input-area');
    let selectedType = 'text';

    typeOptions.forEach(option => {
        option.addEventListener('click', () => {
            const type = option.dataset.type;
            selectedType = type;

            // Update selection state
            typeOptions.forEach(opt => opt.classList.remove('selected'));
            option.classList.add('selected');

            // Show appropriate input
            inputAreas.forEach(area => area.style.display = 'none');

            if (type === 'text') {
                document.getElementById('input-text').style.display = 'block';
            } else if (type === 'url') {
                document.getElementById('input-url').style.display = 'block';
            } else {
                document.getElementById('input-file').style.display = 'block';
                updateFileHints(type);
            }
        });
    });

    // ---- File Upload ----
    const fileDropZone = document.getElementById('file-drop-zone');
    const fileInput = document.getElementById('file-input');
    let selectedFile = null;

    if (fileDropZone) {
        fileDropZone.addEventListener('click', () => fileInput.click());

        fileDropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            fileDropZone.style.borderColor = 'var(--accent-primary)';
        });

        fileDropZone.addEventListener('dragleave', () => {
            fileDropZone.style.borderColor = 'var(--border-color)';
        });

        fileDropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            fileDropZone.style.borderColor = 'var(--border-color)';
            if (e.dataTransfer.files.length > 0) {
                handleFileSelect(e.dataTransfer.files[0]);
            }
        });
    }

    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileSelect(e.target.files[0]);
            }
        });
    }

    function handleFileSelect(file) {
        selectedFile = file;
        const preview = document.getElementById('file-preview');
        const nameEl = document.getElementById('file-name');
        const sizeEl = document.getElementById('file-size');

        if (preview && nameEl && sizeEl) {
            preview.style.display = 'block';
            nameEl.textContent = `📄 ${file.name}`;
            sizeEl.textContent = `${(file.size / 1024 / 1024).toFixed(2)} MB`;
        }
    }

    function updateFileHints(type) {
        const uploadIcon = document.getElementById('upload-icon');
        const fileTypesHint = document.getElementById('file-types-hint');
        const fileLabel = document.getElementById('file-label');

        const hints = {
            screenshot: { icon: '📸', types: 'JPEG, PNG, WebP', label: 'Upload screenshot', accept: 'image/*' },
            image: { icon: '🖼️', types: 'JPEG, PNG, WebP', label: 'Upload image', accept: 'image/*' },
            audio: { icon: '🎵', types: 'MP3, WAV, OGG, M4A', label: 'Upload audio', accept: 'audio/*' },
            video: { icon: '🎬', types: 'MP4, WebM, MOV', label: 'Upload video', accept: 'video/*' },
        };

        const hint = hints[type] || hints.screenshot;
        if (uploadIcon) uploadIcon.textContent = hint.icon;
        if (fileTypesHint) fileTypesHint.textContent = `Supported: ${hint.types}`;
        if (fileLabel) fileLabel.textContent = hint.label;
        if (fileInput) fileInput.accept = hint.accept;

        // Reset file selection
        selectedFile = null;
        const preview = document.getElementById('file-preview');
        if (preview) preview.style.display = 'none';
    }

    // ---- Analyze Button ----
    const analyzeBtn = document.getElementById('analyze-btn');
    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', async () => {
            const languageHint = document.getElementById('language-select')?.value || 'auto';
            let payload = '';

            if (selectedType === 'text') {
                payload = document.getElementById('text-input')?.value || '';
                if (!payload.trim()) {
                    alert('Please enter a message to analyze.');
                    return;
                }
            } else if (selectedType === 'url') {
                payload = document.getElementById('url-input')?.value || '';
                if (!payload.trim()) {
                    alert('Please enter a URL to analyze.');
                    return;
                }
            } else {
                if (!selectedFile) {
                    alert('Please select a file to upload.');
                    return;
                }
                // Convert to base64
                payload = await fileToBase64(selectedFile);
            }

            // Show loading
            showLoading(`Analyzing ${selectedType}...`);

            try {
                const result = await submitAnalysis(selectedType, payload, languageHint);

                // Store result in session storage for the result page
                sessionStorage.setItem('surakshanet-result', JSON.stringify(result));

                // Save to history
                saveToHistory(selectedType, payload, result);

                // Navigate to result page
                window.location.href = 'result.html';
            } catch (error) {
                hideLoading();
                alert('Analysis failed: ' + error.message);
            }
        });
    }

    // ---- History Page ----
    const historyList = document.getElementById('history-list');
    if (historyList) {
        renderHistory();
    }
});


// ---- Utility Functions ----

function fileToBase64(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => {
            const base64 = reader.result.split(',')[1]; // Remove data URL prefix
            resolve(base64);
        };
        reader.onerror = reject;
        reader.readAsDataURL(file);
    });
}

function showLoading(text) {
    const overlay = document.getElementById('loading-overlay');
    const loadingText = document.getElementById('loading-text');
    if (overlay) overlay.classList.add('active');
    if (loadingText) loadingText.textContent = text || 'Analyzing...';
}

function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) overlay.classList.remove('active');
}

function saveToHistory(contentType, payload, result) {
    const history = JSON.parse(localStorage.getItem('surakshanet-history') || '[]');
    const typeIcons = { text: '📝', url: '🔗', screenshot: '📸', image: '🖼️', audio: '🎵', video: '🎬' };

    history.unshift({
        type: contentType,
        icon: typeIcons[contentType] || '📋',
        preview: contentType === 'text' ? payload.substring(0, 80) :
                 contentType === 'url' ? payload : `${contentType} file`,
        riskScore: result.risk_score,
        verdict: result.verdict,
        timestamp: new Date().toISOString(),
        result: result,
    });

    // Keep only last 20 entries
    if (history.length > 20) history.length = 20;
    localStorage.setItem('surakshanet-history', JSON.stringify(history));
}

function renderHistory() {
    const historyList = document.getElementById('history-list');
    const emptyState = document.getElementById('empty-history');
    const history = JSON.parse(localStorage.getItem('surakshanet-history') || '[]');

    if (history.length === 0) {
        if (historyList) historyList.style.display = 'none';
        if (emptyState) emptyState.style.display = 'block';
        return;
    }

    if (emptyState) emptyState.style.display = 'none';
    if (!historyList) return;

    historyList.innerHTML = history.map((item, i) => {
        const riskClass = getRiskClass(item.riskScore);
        const timeAgo = getTimeAgo(item.timestamp);

        return `
            <div class="history-card" onclick="viewResult(${i})" id="history-card-${i}">
                <div class="history-type">${item.icon}</div>
                <div class="history-info">
                    <div class="preview">${escapeHtml(item.preview)}</div>
                    <div class="time">${timeAgo}</div>
                </div>
                <div class="history-score ${riskClass}">${item.riskScore}</div>
            </div>
        `;
    }).join('');
}

function viewResult(index) {
    const history = JSON.parse(localStorage.getItem('surakshanet-history') || '[]');
    if (history[index]) {
        sessionStorage.setItem('surakshanet-result', JSON.stringify(history[index].result));
        window.location.href = 'result.html';
    }
}

function getRiskClass(score) {
    if (score <= 25) return 'risk-low';
    if (score <= 50) return 'risk-medium';
    if (score <= 75) return 'risk-high';
    return 'risk-critical';
}

function getTimeAgo(timestamp) {
    const diff = Date.now() - new Date(timestamp).getTime();
    const mins = Math.floor(diff / 60000);
    if (mins < 1) return 'Just now';
    if (mins < 60) return `${mins}m ago`;
    const hours = Math.floor(mins / 60);
    if (hours < 24) return `${hours}h ago`;
    return `${Math.floor(hours / 24)}d ago`;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
