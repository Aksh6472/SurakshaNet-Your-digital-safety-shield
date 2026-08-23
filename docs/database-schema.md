# SurakshaNet — Database Schema Reference

## Privacy Classification Legend
- 🟢 **No PII** — Contains only aggregated, non-personal data
- 🟡 **Anonymous Reference** — Contains anonymous session tokens (not personally identifying)
- 🔴 **PROHIBITED** — This classification should never appear in our schema

---

## BigQuery Tables

### Dataset: `surakshanet_data`

#### Table: `scam_corpus` 🟢
Known scam patterns used as secondary detection signal.

| Column | Type | Description |
|--------|------|-------------|
| `pattern_id` | STRING | Unique identifier for this scam pattern |
| `pattern_text` | STRING | Description of the scam behavior |
| `category` | STRING | e.g., phishing, impersonation, upi_fraud, courier_scam |
| `source` | STRING | PhishTank, OpenPhish, CERT-In, user_reports |
| `confidence` | FLOAT | Reliability score (0.0–1.0) |
| `region` | STRING | Geographic relevance (e.g., IN-MH, IN-KA) |
| `language` | STRING | Language code (en, hi, ta, te) |
| `last_seen` | TIMESTAMP | When this pattern was last observed |

**Partitioned by:** `last_seen`

#### Table: `url_reputation` 🟢
Domain reputation data for URL phishing detection.

| Column | Type | Description |
|--------|------|-------------|
| `domain_hash` | STRING | SHA-256 hash of the normalized domain |
| `is_malicious` | BOOLEAN | Known-malicious flag |
| `matched_official_domain` | STRING | Legitimate domain this typosquats (if any) |
| `last_checked` | TIMESTAMP | When this domain was last analyzed |

**Optimized for:** Fast lookup by `domain_hash`

#### Table: `official_domains` 🟢
Curated list of legitimate Indian bank and government domains.

| Column | Type | Description |
|--------|------|-------------|
| `domain` | STRING | Official domain name |
| `institution_name` | STRING | e.g., State Bank of India, UIDAI |
| `category` | STRING | bank, government, telecom, utility |

**Manually curated.** Review cadence: weekly during active development.

#### Table: `report_events` 🟢
Aggregated, consented scam reports. **No raw content stored.**

| Column | Type | Description |
|--------|------|-------------|
| `report_id` | STRING | Unique report identifier |
| `content_hash` | STRING | Hash of the reported content (not the content itself) |
| `risk_score` | FLOAT | Risk score at time of report |
| `user_confirmed_scam` | BOOLEAN | User explicitly confirmed this is a scam |
| `region` | STRING | Geographic region (if available) |
| `reported_at` | TIMESTAMP | When the report was submitted |

**Partitioned by:** `reported_at`  
**Privacy note:** This table explicitly excludes raw message text, media references, or session identifiers.

---

## Firestore Collections

### Collection: `sessions` 🟡
Anonymous user sessions. No personally identifying information.

| Field | Type | Description |
|-------|------|-------------|
| `session_token` | string | Firebase anonymous auth UID (also document ID) |
| `created_at` | timestamp | Session creation time |
| `last_active` | timestamp | Last activity time |
| `request_count` | number | Rate-limiting counter |

**Document ID:** Firebase anonymous auth UID  
**Security rules:** Client can only read/write own session document

### Collection: `analysis_requests` 🟡
Metadata about submitted content. **No raw content stored here.**

| Field | Type | Description |
|-------|------|-------------|
| `request_id` | string | UUID v4 (also document ID) |
| `session_id` | string | Anonymous session that submitted this |
| `content_type` | string | text, url, screenshot, image, audio, video |
| `status` | string | processing, complete, partial_degraded |
| `storage_path` | string | Cloud Storage object path (for media only) |
| `result` | map | Full analysis result (populated on completion) |
| `created_at` | timestamp | Request submission time |
| `completed_at` | timestamp | Analysis completion time |

**Document ID:** Request UUID  
**Privacy note:** `storage_path` becomes invalid after 24h when Cloud Storage deletes the object. This is intentional.

### Collection: `report_consent` 🟡
Pending and completed reporting actions.

| Field | Type | Description |
|-------|------|-------------|
| `request_id` | string | The analysis request being reported |
| `user_confirmed_scam` | boolean | User confirmed this is a scam |
| `consent_share` | boolean | User consents to share with cybercrime cell |
| `submitted_at` | timestamp | Report submission time |

**Dependency:** Report is written to BigQuery `report_events` only when BOTH boolean fields are true.  
**TTL:** Documents expire after processing.

### Collection: `analytics_summary` 🟢
Operational metrics. Aggregated at daily/hourly level only.

| Field | Type | Description |
|-------|------|-------------|
| `date` | string | Date key (YYYY-MM-DD) |
| `requests_by_type` | map | Count per content type |
| `cache_hit_rate` | number | Daily cache hit percentage |
| `avg_latency_ms` | map | Average latency per pipeline |
| `total_reports` | number | Daily report count |

**Access:** Internal monitoring only. Never exposed to end users.

---

## Indexes

### BigQuery
- `url_reputation` — Clustered by `domain_hash` for fast lookups
- `report_events` — Partitioned by `reported_at` for time-range queries

### Firestore Composite Indexes
- `analysis_requests` — (`session_id` ASC, `created_at` DESC) for session history
- `analysis_requests` — (`session_id` ASC, `status` ASC) for active request polling

---

## Cross-Reference: Cloud Storage

Media objects stored at: `gs://{MEDIA_BUCKET}/{request_id}/{filename}`

- **Lifecycle rule:** Auto-delete after 24 hours
- **Relationship:** Firestore `analysis_requests.storage_path` holds the GCS path
- **After 24h:** GCS object deleted; Firestore document retains analysis result but media cannot be replayed
- **This is intentional** — a privacy trade-off, not a bug

---

## Privacy Verification Checklist

| Store | Contains Raw Content? | Contains PII? | Verified By |
|-------|----------------------|---------------|-------------|
| BigQuery `scam_corpus` | ❌ No | ❌ No | Privacy Reviewer |
| BigQuery `url_reputation` | ❌ No (hashes only) | ❌ No | Privacy Reviewer |
| BigQuery `official_domains` | ❌ No | ❌ No | Privacy Reviewer |
| BigQuery `report_events` | ❌ No (hashes only) | ❌ No | Privacy Reviewer |
| Firestore `sessions` | ❌ No | ❌ No (anonymous tokens) | Privacy Reviewer |
| Firestore `analysis_requests` | ❌ No (metadata only) | ❌ No | Privacy Reviewer |
| Firestore `report_consent` | ❌ No | ❌ No | Privacy Reviewer |
| Firestore `analytics_summary` | ❌ No | ❌ No | Privacy Reviewer |
| Cloud Storage media | ✅ Yes (temporary) | ❌ No | Auto-deleted after 24h |
