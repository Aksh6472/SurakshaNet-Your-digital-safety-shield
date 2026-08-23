<div align="center">

# 🛡️ SurakshaNet — Your Digital Safety Shield

### AI-Powered Trust & Safety · Scam Detection · Deepfake Shield

[![Google AI Hackathon](https://img.shields.io/badge/Google%20AI-Hackathon%202026-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![Gemini API](https://img.shields.io/badge/Powered%20by-Gemini%20API-8E75B2?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/gemini-api)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

**An AI-powered, citizen-facing platform that accepts suspicious text, URLs, screenshots, images, audio, and video, and returns a 0–100 risk score with plain-language red flags and one recommended action.**

[Live Demo](#) · [Documentation](docs/) · [Architecture](docs/architecture.md) · [API Reference](docs/api-contract.md)

</div>

---

## 🎯 Project Objective

Build an AI-powered, citizen-facing platform that accepts suspicious text, URLs, screenshots, images, audio, and video, and returns a **0–100 risk score** with **plain-language red flags** and **one recommended action**. Every feature in this repository serves this single objective.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND                                  │
│  Home Page → Analyze Page → Loading States → Risk Score Screen  │
│  [Voice Playback] [Report Button] [History] [Accessibility]     │
└─────────────────┬───────────────────────────────────────────────┘
                  │ HTTPS
┌─────────────────▼───────────────────────────────────────────────┐
│                   API GATEWAY (FastAPI on Cloud Run)             │
│  POST /v1/analyze  │  GET /v1/status/{id}  │  POST /v1/report  │
│  [Session Mgmt] [Validation] [Rate Limiting] [Structured Logs] │
└────────┬──────────────────────────────┬─────────────────────────┘
         │ Sync (<2s)                   │ Async (Pub/Sub)
┌────────▼──────────┐    ┌─────────────▼──────────────────────────┐
│ TEXT & URL PIPELINE│    │       MEDIA WORKER POOL (Cloud Run)    │
│ • Gemini Text     │    │ • Screenshot OCR (Gemini Multimodal)   │
│ • Safe Browsing   │    │ • Image Deepfake (Vertex AI Vision)    │
│ • Typosquat Check │    │ • Audio Clone (Speech-to-Text + Spec.) │
│ • BigQuery Corpus │    │ • Video Deepfake (Frame Sampling)      │
└────────┬──────────┘    └─────────────┬──────────────────────────┘
         │                              │
┌────────▼──────────────────────────────▼─────────────────────────┐
│                    RESULT AGGREGATOR                             │
│  Weighted Ensemble → Risk Score (0-100) → Classification        │
│  Low (0-25) │ Medium (26-50) │ High (51-75) │ Critical (76-100) │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                   RESPONSE COMPOSER                              │
│  Red-Flag Templates → Localization (EN/HI/TA/TE) → TTS Audio   │
└─────────────────────────────────────────────────────────────────┘
```

**Data Layer:** Firebase (Auth + Firestore) · BigQuery · Cloud Storage (24h TTL) · Redis Cache

---

## 🔬 Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **AI Core** | Gemini API | Text classification, structured red-flag JSON, multimodal OCR |
| **Vision** | Vertex AI Vision | Deepfake artifact classification (lighting, compression, blending) |
| **Speech** | Cloud Speech-to-Text | Audio transcription for scam pattern detection |
| **Voice** | Cloud Text-to-Speech | Verdict voice playback for low-literacy users |
| **Translation** | Cloud Translation API | UI chrome localization only (never safety-critical text) |
| **Bot** | Dialogflow | WhatsApp bot conversation routing |
| **Auth** | Firebase Auth | Anonymous sessions only (no login required) |
| **Database** | Firestore | Session, request status, consent tracking |
| **Analytics** | BigQuery | Scam corpus, URL reputation, aggregated reports |
| **Storage** | Cloud Storage | Media uploads with 24-hour auto-deletion |
| **Cache** | Redis | SHA-256 (text/URL) + perceptual hash (media) caching |
| **Compute** | Cloud Run | Auto-scaling API Gateway + Worker Pool |
| **Queue** | Cloud Pub/Sub | Async media processing dispatch |
| **Safety** | Safe Browsing API | Known malicious URL lookup |

---

## 📋 Features

### Content Analysis (6 Types)
- **📝 Text** — Detects urgency language, impersonation, payment fraud, OTP scams, reward scams
- **🔗 URL** — Safe Browsing lookup, typosquat detection, bank/government domain verification
- **📸 Screenshot** — OCR extraction → text pipeline reuse with visual context
- **🖼️ Image** — Face detection + deepfake artifact analysis (lighting, compression, blending)
- **🎵 Audio** — Parallel transcription + voice-clone spectral analysis
- **🎬 Video** — Frame sampling + image pipeline reuse + audio extraction

### Intelligence
- **Composite Risk Score** — Weighted ensemble across all signals (0-100)
- **Red-Flag Cards** — Individual concerns with codes, explanations, confidence
- **Explainable AI** — Human-reviewed, plain-language templates (never raw model output)
- **BigQuery Corpus** — Known scam pattern matching as secondary signal

### Accessibility & Privacy
- **🔊 Voice Playback** — Localized verdict read aloud via Cloud TTS
- **🌍 Multilingual** — English, Hindi, Tamil, Telugu + Hinglish support
- **♿ Accessibility Mode** — Larger text, auto-playback, simplified layout
- **🔒 Privacy-First** — No login, 24h media TTL, no PII storage, consent-before-report

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Google Cloud account with Gemini API access
- (Optional) Redis for caching
- (Optional) Firebase project for session management

### Local Development

```bash
# 1. Clone the repository
git clone https://github.com/Aksh6472/SurakshaNet-Your-digital-safety-shield.git
cd SurakshaNet-Your-digital-safety-shield

# 2. Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r backend/requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your actual API keys

# 5. Run the backend server
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 6. Open the frontend
# Open frontend/index.html in your browser
# Or serve with: python -m http.server 3000 --directory frontend
```

### Docker

```bash
docker-compose up --build
```

---

## 📁 Project Structure

```
SurakshaNet/
├── README.md                     # This file
├── PLANNING.md                   # Phase 1 planning document
├── .gitignore                    # Security-first gitignore
├── .env.example                  # Environment template (no secrets)
├── docs/                         # All project documentation
├── backend/                      # FastAPI backend
│   ├── main.py                   # Application entrypoint
│   ├── config.py                 # Configuration loader
│   ├── routes/                   # API endpoints
│   ├── schemas/                  # Request/response models
│   ├── services/                 # Business logic & AI pipelines
│   ├── utils/                    # Shared utilities
│   ├── data/                     # Constants, templates, mappings
│   ├── workers/                  # Async media processing
│   └── tests/                    # Unit & integration tests
├── frontend/                     # Client-side application
│   ├── index.html                # Home page
│   ├── analyze.html              # Content submission
│   ├── result.html               # Risk score display
│   ├── css/style.css             # Design system
│   └── js/                       # Application logic
├── data/                         # Seed data & datasets
├── scripts/                      # Setup & deployment scripts
├── Dockerfile                    # Container build
└── docker-compose.yml            # Local dev stack
```

---

## 🔐 Privacy & Security Principles

| Rule | Enforcement |
|------|-------------|
| **No login required** | Firebase Anonymous Auth only |
| **No PII storage** | Schema validation rejects unauthorized fields |
| **24-hour media TTL** | Cloud Storage lifecycle rule (infrastructure-level) |
| **Advisory-only** | No auto-block, auto-delete, or auto-file; consent flag required |
| **Consent-before-report** | Dual boolean consent at API schema level |
| **No raw content in logs** | Structured logging with content excluded |
| **Credentials in Secret Manager** | .gitignore + secret scanning |

---

## 🌐 Supported Languages

| Language | Status | Template Review |
|----------|--------|----------------|
| English | ✅ Full | Human-reviewed |
| Hindi | ✅ Full | Human-reviewed |
| Tamil | ✅ Full | Human-reviewed |
| Telugu | ✅ Full | Human-reviewed |
| Hinglish (code-mixed) | ✅ Detection | First-class input type |

> Safety-critical verdict text uses **human-reviewed templates only**. The Cloud Translation API is used exclusively for UI chrome elements, never for red-flag explanations or recommended actions.

---

## 📊 API Reference

See the full [API Contract](docs/api-contract.md) for details.

### Quick Reference

| Endpoint | Method | Description | Response |
|----------|--------|-------------|----------|
| `/v1/analyze` | POST | Submit content for analysis | 200 (sync) or 202 (async) |
| `/v1/status/{request_id}` | GET | Poll async request status | 200 with status |
| `/v1/report` | POST | Report confirmed scam | 200 |
| `/health` | GET | Service health check | 200 |

### Response Shape

```json
{
  "request_id": "uuid-v4",
  "risk_score": 78,
  "verdict": "High",
  "red_flags": [
    {
      "code": "URGENCY_LANGUAGE",
      "explanation": "This message uses urgent time pressure...",
      "confidence": 0.92
    }
  ],
  "recommended_action": "do_not_click",
  "action_text": "Do not click any links in this message...",
  "content_type": "text",
  "language": "en",
  "is_partial": false,
  "report_option": "/v1/report",
  "timestamp": "2026-08-23T10:00:00Z"
}
```

---

## 📚 Documentation

- [Architecture & Design Decisions](docs/architecture.md)
- [API Contract](docs/api-contract.md)
- [Database Schema](docs/database-schema.md)
- [Privacy Policy](docs/privacy-policy.md)
- [Data Sources](docs/data-sources.md)
- [Red-Flag Codes & Templates](docs/red-flag-codes.md)
- [Performance & Caching](docs/performance.md)

---

## 🧪 Testing

```bash
# Run all tests
cd backend
python -m pytest tests/ -v

# Run specific pipeline tests
python -m pytest tests/test_text_analysis.py -v
python -m pytest tests/test_url_analysis.py -v
python -m pytest tests/test_result_aggregator.py -v
```

---

## 🚢 Deployment

See [scripts/](scripts/) for automated GCP setup and deployment:

```bash
# Set up Google Cloud resources
./scripts/setup_gcloud.sh

# Create BigQuery tables and load seed data
./scripts/setup_bigquery.sh
python scripts/load_seed_data.py

# Deploy to Cloud Run
./scripts/deploy.sh
```

---

## 🤝 Contributing

1. Read [PLANNING.md](PLANNING.md) before touching code
2. Check every feature against the [scope list](PLANNING.md#scope)
3. Run tests before every commit
4. Never commit credentials (check `.gitignore`)
5. Follow the privacy rules in [docs/privacy-policy.md](docs/privacy-policy.md)

---

## 📄 License

This project is built for the Google AI Hackathon 2026.

---

<div align="center">

**Built with ❤️ using Google AI technologies**

[Gemini API](https://ai.google.dev/) · [Vertex AI](https://cloud.google.com/vertex-ai) · [Firebase](https://firebase.google.com/) · [Cloud Run](https://cloud.google.com/run)

</div>
