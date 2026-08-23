# SurakshaNet — Project Planning Document
## Phase 1: Complete Requirement Analysis

---

## 1.1 Project Objective

**Build an AI-powered, citizen-facing platform that accepts suspicious text, URLs, screenshots, images, audio, and video, and returns a 0–100 risk score with plain-language red flags and one recommended action.**

Every technical decision in this repository is checked against this single sentence. Any feature that does not serve this objective is out of scope by default.

---

## 1.2 Target Users

| User Type | Need | Action in System |
|-----------|------|-----------------|
| **Citizens** | Check whether suspicious content is a scam or deepfake | Submit content, receive risk score, optionally report |
| **Elderly / Low-literacy users** | Understand results without reading complex text | Hear verdict via voice playback in regional language |
| **Regional-language users** | Interact in their own language including code-mixed Hinglish | Submit in any pilot language, receive localized results |
| **Cybercrime Cell / CERT-In** | Access aggregated scam pattern data for investigations | Consume anonymized, aggregated reports from BigQuery |
| **Platform Administrators** | Monitor system health and accuracy | View operational dashboards, review flagged patterns |

---

## 1.3 Expected Output Contract

### Plain English
A single analysis request returns: a risk score between 0 and 100, a verdict label (Low/Medium/High/Critical), a list of red-flag objects each containing a code, an explanation, and a confidence value, a recommended action string, localized action text, and an optional report endpoint reference.

### JSON Contract

```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "risk_score": 78,
  "verdict": "High",
  "red_flags": [
    {
      "code": "URGENCY_LANGUAGE",
      "explanation": "This message uses urgent time pressure to make you act without thinking.",
      "confidence": 0.92
    },
    {
      "code": "PAYMENT_REQUEST",
      "explanation": "This message asks you to send money or share payment details.",
      "confidence": 0.85
    }
  ],
  "recommended_action": "do_not_click",
  "action_text": "Do not click any links in this message. If you receive a similar message again, block the sender.",
  "content_type": "text",
  "language": "en",
  "is_partial": false,
  "report_option": "/v1/report",
  "timestamp": "2026-08-23T10:00:00Z"
}
```

Every downstream phase produces data that feeds this exact output shape.

---

## 1.4 Scope — Included Features

- [x] Text scam detection (urgency, impersonation, payment fraud, OTP, rewards, courier, emotional manipulation)
- [x] URL phishing detection (Safe Browsing, typosquat, bank/gov domain verification)
- [x] Screenshot OCR analysis (Gemini Multimodal → text pipeline)
- [x] Image deepfake detection (face detection + artifact analysis)
- [x] Audio voice-clone detection (transcription + spectral analysis)
- [x] Video deepfake analysis (frame sampling + audio extraction)
- [x] Composite risk score (weighted ensemble, calibrated)
- [x] Explainable red flags (fixed codes, human-reviewed templates)
- [x] Multilingual support (EN, HI, TA, TE + Hinglish)
- [x] Voice-first interface (TTS playback of verdicts)
- [x] Anonymous usage (no login required)
- [x] Optional cybercrime reporting (dual consent required)

---

## 1.5 Out-of-Scope Features

| Excluded Feature | Reason |
|-----------------|--------|
| Automatic payment blocking | Advisory-only constraint; requires explicit user action |
| Automatic message deletion | System must never take irreversible action on user's behalf |
| Automatic police report filing | Requires explicit, separate consent for each report |
| Permanent raw content storage | Privacy-first: 24h TTL on all uploaded media |
| Live translation of verdict text | Safety-critical text uses human-reviewed templates only |
| Fully synchronous video/audio | Compute cost requires async worker isolation |

### Rejected Ideas
- Real-time message interception: Too invasive; contradicts advisory-only principle
- Social media account verification: Outside core scam-detection mission
- Blockchain-based evidence chain: Unnecessary complexity for hackathon scope
- Real-time collaboration between users: Privacy risk outweighs benefit

---

## 1.6 Technology Mapping

| Pipeline Stage | Service | Why This Service |
|---------------|---------|-----------------|
| Text classification & red-flag JSON | **Gemini API** | Native structured JSON output; multilingual; few-shot capable |
| Deepfake artifact classification | **Vertex AI Vision** | Purpose-built for image classification with confidence scores |
| OCR & scene understanding | **Gemini Multimodal** | Handles chat screenshots, notification banners, mixed content |
| Audio transcription | **Cloud Speech-to-Text** | Indian language support; real-time streaming capable |
| Voice playback | **Cloud Text-to-Speech** | Natural-sounding voices in Indian languages |
| UI chrome translation | **Cloud Translation API** | Scoped to non-safety-critical text only |
| WhatsApp bot routing | **Dialogflow** | Conversation flow management; WhatsApp integration |
| URL threat lookup | **Safe Browsing API** | Google's maintained malicious URL database |

---

## 1.7 Privacy-First Design Rules

> These four rules must be checked before every schema decision in Phase 4.

1. **No login required** to use the core product — only anonymous session tokens
2. **Only anonymous session tokens** are stored — no email, phone, or social identity
3. **Uploaded media is retained for maximum 24 hours** — enforced by Cloud Storage lifecycle rule
4. **No table stores raw per-user content** — BigQuery holds only aggregated, non-personal data

**Privacy Reviewer:** Designated team member must reject any schema or API field violating these rules.

---

## 1.8 Advisory-Only System Constraint

The platform must **never**:
- Auto-block a payment
- Auto-delete a message
- Auto-file a report on the user's behalf

Every irreversible action requires an **explicit, separate consent flag** captured at the API layer. This is enforced by the request schema itself, not only by a UI checkbox.

> This constraint is non-negotiable even under hackathon judging pressure to appear more automated.

---

## 1.9 Multilingual Support Plan

### Pilot Languages (Priority Order)
1. **English** — Baseline; all templates authored in English first
2. **Hindi** — Largest population share; critical for North India
3. **Hinglish** (code-mixed) — First-class input type, not an edge case
4. **Tamil** — Major South Indian language
5. **Telugu** — Major South Indian language

### Deferred Languages
- Kannada, Malayalam, Bengali, Marathi, Gujarati — deferred to Phase 2 rollout

### Detection Strategy
- **Default:** Automatic language detection (not manual selection)
- **Fallback:** Manual override only when auto-detection confidence is low
- **Code-mixed:** Hinglish detected and processed natively by Gemini prompt

---

## 1.10 Architecture — Two-Pipeline Split

### Synchronous Path (< 2 seconds)
- Text → Normalize → Gemini Classification → BigQuery Corpus → Result Aggregator
- URL → Normalize → Safe Browsing + Typosquat + BigQuery → Result Aggregator

### Asynchronous Path (via Pub/Sub)
- Screenshot → Cloud Storage → OCR → Text Pipeline → Result Aggregator
- Image → Cloud Storage → Face Detection → Artifact Analysis → Result Aggregator
- Audio → Cloud Storage → [Transcription ‖ Voice Clone Detection] → Result Aggregator
- Video → Cloud Storage → [Frame Sampling → Image Pipeline ‖ Audio Extraction → Audio Pipeline] → Result Aggregator

### Convergence
Both paths converge into: **Result Aggregator → Response Composer → Localized Response**

---

## 1.11 Core Assumptions

1. **Content is disposable, not archival** — Citizens want a verdict, not permanent storage
2. **Traffic is highly correlated** — The same scam is mass-forwarded to many citizens simultaneously
3. **Deepfake detection need not be perfect at launch** — Honest confidence scores matter more than false certainty
4. **Peak load is campaign-driven and bursty** — Spikes during active scam waves, not steady traffic

---

## 1.12 Scale Estimates (Pilot)

| Metric | Estimate |
|--------|----------|
| Monthly Active Users | ~50,000 |
| Daily Active Users | ~5,000 |
| Average checks per user per day | 3 |
| Average QPS | ~0.2 |
| Peak QPS (campaign burst) | ~10 |
| Video content share | <5% of volume, >40% of compute cost |

> Video traffic is small in volume but disproportionately expensive in compute. This drives the worker-isolation decision.

---

## 1.13 Primary API Contract

### Submit Content
```
POST /v1/analyze
Content-Type: application/json

{
  "content_type": "text|url|screenshot|image|audio|video",
  "payload": "<text or base64 or file reference>",
  "language_hint": "auto|en|hi|ta|te",
  "session_id": "<anonymous session token>"
}
```

**Text/URL:** Returns synchronous 200 with full result  
**Media:** Returns asynchronous 202 with `{ "request_id": "...", "status_url": "/v1/status/{id}" }`

Both response shapes produce the same red-flag and recommendation structure defined in Section 1.3.

---

## 1.14 Planning Phase Sign-Off

This document combines:
- ✅ Objective (1.1)
- ✅ Users (1.2)
- ✅ Scope (1.4) and Exclusions (1.5)
- ✅ Technology choices (1.6)
- ✅ Privacy rules (1.7) and Advisory-only rule (1.8)
- ✅ Language plan (1.9)
- ✅ Architecture sketch (1.10)
- ✅ Scale estimate (1.12)
- ✅ API contract (1.13)

**This document is the single source of truth for any disagreement about what the system is supposed to do.**
