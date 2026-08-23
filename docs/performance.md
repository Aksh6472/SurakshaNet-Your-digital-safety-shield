# SurakshaNet — Performance & Caching Strategy

## Latency Targets

| Path | Target | Rationale |
|------|--------|-----------|
| Text/URL (sync) p99 | <2 seconds | Citizens expect near-instant feedback for text |
| Screenshot (async) | <15 seconds | OCR + text analysis pipeline |
| Image (async) | <20 seconds | Face detection + artifact analysis |
| Audio (async) | <30 seconds | Parallel transcription + voice-clone analysis |
| Video (async) | <60 seconds | Frame sampling + visual + audio pipelines |
| Cache hit (any type) | <200ms | Return cached result without any AI call |

## Caching Strategy

### Key Strategy by Content Type

| Content Type | Hash Method | Key Source | Rationale |
|-------------|-------------|-----------|-----------|
| Text | SHA-256 | Normalized text | Exact-match; scam messages forwarded identically |
| URL | SHA-256 | Normalized URL | Exact-match after stripping tracking params |
| Screenshot | pHash + Hamming | Image pixels | Near-duplicate tolerance for re-compression |
| Image | pHash + Hamming | Image pixels | Same image shared with minor edits |
| Audio | Content hash | Audio waveform | Same voice note forwarded across users |
| Video | pHash (frames) | Sample frames | Same video re-compressed as it spreads |

### Cache Configuration

- **Backend:** Redis (Memorystore on GCP)
- **TTL:** 24 hours (matches media retention policy)
- **Eviction:** allkeys-lru
- **Hamming distance tolerance:** 10 bits (for perceptual hashes)
- **Target campaign hit rate:** >90%

### Why Cache-First?

During active scam campaigns, the same message/image/video is forwarded to thousands of citizens simultaneously. Without caching, each identical submission triggers a full AI pipeline (Gemini API call, Safe Browsing lookup, etc.). With cache-first:

1. First citizen triggers full analysis (~2s for text, ~30s for video)
2. Result cached under content hash
3. All subsequent identical/near-identical submissions served from cache (<200ms)
4. During a campaign with 1000 victims: 1 AI call instead of 1000

## Autoscaling Configuration

### API Gateway (Cloud Run Service A)
- **Min instances:** 1 (always warm)
- **Max instances:** 10
- **Concurrency per instance:** 80
- **Scale trigger:** CPU utilization 70%

### Media Workers (Cloud Run Service B)
- **Min instances:** 0 (scale to zero when idle)
- **Max instances:** 5
- **Concurrency per instance:** 1 (one video at a time per instance)
- **Scale trigger:** Pub/Sub backlog

### Queue Management
- **Pub/Sub ack deadline:** 120 seconds (for video processing)
- **Dead-letter topic:** Captures messages failing 3+ times
- **Backpressure threshold:** 50 pending messages → degraded mode

## Monitoring Metrics

| Metric | Dashboard | Alert Threshold |
|--------|-----------|----------------|
| Request volume by type | Cloud Monitoring | N/A (informational) |
| Cache hit rate | Cloud Monitoring | <70% (warn) |
| p99 latency (sync path) | Cloud Monitoring | >3s (critical) |
| p99 latency (async path) | Cloud Monitoring | >120s (warn) |
| Worker queue depth | Cloud Monitoring | >50 (backpressure) |
| Error rate | Cloud Monitoring | >5% (critical) |
