# SurakshaNet — Architecture & Design Decisions

## System Architecture

### Overview
SurakshaNet follows a **two-pipeline split architecture** with a shared convergence layer:

1. **Synchronous Pipeline** — Text & URL analysis (<2 second response)
2. **Asynchronous Pipeline** — Screenshot, Image, Audio, Video (via Pub/Sub workers)
3. **Convergence Layer** — Result Aggregator → Response Composer → Localized Response

### Request Flow

```
Citizen → Frontend → API Gateway (FastAPI)
                         │
                    ┌────┴────┐
                    │ Validate │
                    │ Session  │
                    │ Route    │
                    └────┬────┘
              ┌──────────┴──────────┐
              │                      │
        ┌─────▼─────┐        ┌──────▼──────┐
        │ SYNC PATH │        │ ASYNC PATH  │
        │ Text/URL  │        │ Pub/Sub     │
        │ <2 sec    │        │ Workers     │
        └─────┬─────┘        └──────┬──────┘
              │                      │
              └──────────┬───────────┘
                    ┌────▼────┐
                    │ Redis   │ ← Cache check before AI calls
                    │ Cache   │
                    └────┬────┘
                    ┌────▼────┐
                    │ Result  │ ← Weighted ensemble scoring
                    │ Aggreg. │
                    └────┬────┘
                    ┌────▼────┐
                    │Response │ ← Template-based explainability
                    │Composer │
                    └────┬────┘
                    ┌────▼────┐
                    │Localize │ ← Human-reviewed templates
                    │ + TTS   │
                    └─────────┘
```

### Service Mapping

| Component | Cloud Service | Justification |
|-----------|--------------|---------------|
| API Gateway | Cloud Run (Service A) | Autoscaling, managed SSL, pay-per-use |
| Media Workers | Cloud Run (Service B) | Independent scaling from gateway |
| Message Queue | Cloud Pub/Sub | Decouples gateway from expensive media processing |
| Session Store | Firestore | Low-latency document lookups, Firebase Auth integration |
| Analytics Store | BigQuery | Cost-effective analytics on aggregated data |
| Media Storage | Cloud Storage | Lifecycle rules for auto-deletion, large file handling |
| Cache | Redis (Memorystore) | Sub-millisecond key-value lookups for duplicate detection |

### Design Decisions

#### 1. Two-Pipeline Split
**Decision:** Separate synchronous and asynchronous processing paths  
**Reason:** Text/URL analysis can complete in <2 seconds; video analysis may take 30+ seconds. A single pipeline would either delay text users or timeout video users.

#### 2. Cache-First Architecture
**Decision:** Check Redis cache before any AI model call  
**Reason:** During active scam campaigns, the same content is forwarded to thousands of citizens. A >90% cache hit rate during campaigns dramatically reduces cost and latency.

#### 3. Worker Isolation for Video
**Decision:** Video workers autoscale independently from the API Gateway  
**Reason:** Video represents <5% of volume but >40% of compute cost. Independent scaling prevents video bursts from starving text/URL processing.

#### 4. Advisory-Only Response
**Decision:** System never takes automatic action; every irreversible step requires explicit consent  
**Reason:** A scared citizen deserves honest information to make their own decision, not an AI system acting on their behalf without consent.

#### 5. Template-Based Explainability
**Decision:** All citizen-facing text comes from human-reviewed templates, never raw model output  
**Reason:** Raw model output can be inconsistent, jargon-heavy, or culturally inappropriate for a stressed user seeking safety guidance.
