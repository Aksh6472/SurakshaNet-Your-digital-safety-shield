# SurakshaNet — API Contract

## Base URL
```
Production: https://surakshanet-api-xxxxx.run.app
Local:      http://localhost:8000
```

## Authentication
All requests use **anonymous session tokens**. No login required.  
The session token is automatically created on first interaction and stored client-side.

---

## Endpoints

### 1. POST /v1/analyze

Submit suspicious content for AI-powered analysis.

**Request:**
```json
{
  "content_type": "text",
  "payload": "Your KYC has expired. Click here to update immediately or your account will be blocked: http://sbi-kyc-update.com",
  "language_hint": "auto",
  "session_id": "anonymous-session-token"
}
```

| Field | Type | Required | Values |
|-------|------|----------|--------|
| `content_type` | string | Yes | `text`, `url`, `screenshot`, `image`, `audio`, `video` |
| `payload` | string | Yes | Plain text, URL string, or base64-encoded media |
| `language_hint` | string | No | `auto` (default), `en`, `hi`, `ta`, `te` |
| `session_id` | string | No | Anonymous session token; created if missing |

**Response — Synchronous (text, url): 200 OK**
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
      "code": "DOMAIN_MISMATCH",
      "explanation": "The link 'sbi-kyc-update.com' looks similar to the real 'onlinesbi.sbi' but is not the official website.",
      "confidence": 0.88,
      "detail": {
        "suspicious_domain": "sbi-kyc-update.com",
        "legitimate_domain": "onlinesbi.sbi"
      }
    }
  ],
  "recommended_action": "do_not_click",
  "action_text": "Do not click any links in this message. To check your KYC status, visit your bank's official website by typing the address directly into your browser, or call the number on the back of your bank card.",
  "content_type": "text",
  "language": "en",
  "is_partial": false,
  "report_option": "/v1/report",
  "timestamp": "2026-08-23T10:00:00Z"
}
```

**Response — Asynchronous (screenshot, image, audio, video): 202 Accepted**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440001",
  "status": "processing",
  "status_url": "/v1/status/550e8400-e29b-41d4-a716-446655440001",
  "estimated_wait_seconds": 15,
  "message": "Your content is being analyzed. Check the status URL for results."
}
```

---

### 2. GET /v1/status/{request_id}

Poll the status of an asynchronous analysis request.

**Response — Processing:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440001",
  "status": "processing",
  "stage": "artifact_analysis",
  "progress_message": "Analyzing image for manipulation signs..."
}
```

**Response — Complete: 200 OK**
Returns the same full result schema as the synchronous 200 response above.

**Response — Partial Degraded: 200 OK**
Same schema as complete, with `"is_partial": true` and fewer red_flags.

---

### 3. POST /v1/report

Submit a confirmed scam report. **Requires explicit dual consent.**

**Request:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "session_id": "anonymous-session-token",
  "user_confirmed_scam": true,
  "consent_share_with_cybercrime_cell": true
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `request_id` | string | Yes | The analysis request being reported |
| `session_id` | string | Yes | Must match the original submission session |
| `user_confirmed_scam` | boolean | Yes | User explicitly confirms this is a scam |
| `consent_share_with_cybercrime_cell` | boolean | Yes | User consents to share with authorities |

**Response: 200 OK**
```json
{
  "report_id": "rpt-550e8400",
  "status": "submitted",
  "message": "Thank you for reporting. Your anonymous report helps protect other citizens."
}
```

**Response: 400 Bad Request** (missing consent)
```json
{
  "error": "consent_required",
  "message": "Both confirmation and consent flags must be explicitly set to true."
}
```

---

### 4. GET /health

Service health check.

**Response: 200 OK**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-08-23T10:00:00Z"
}
```

---

## Error Responses

All errors follow a consistent shape:

```json
{
  "error": "error_code",
  "message": "Human-readable description for the client.",
  "request_id": "if-available"
}
```

| Status | Error Code | Description |
|--------|-----------|-------------|
| 400 | `validation_error` | Invalid request format or content type |
| 404 | `not_found` | Request ID does not exist or has expired |
| 429 | `rate_limit_exceeded` | Too many requests from this session |
| 500 | `internal_error` | Unexpected server error (details logged server-side only) |
| 503 | `service_unavailable` | Upstream AI service temporarily unavailable |

---

## Risk Score Classification

| Range | Verdict | Color | Meaning |
|-------|---------|-------|---------|
| 0–25 | Low | 🟢 Green | No significant red flags found |
| 26–50 | Medium | 🟡 Yellow | Some concerns; verify independently |
| 51–75 | High | 🟠 Orange | Multiple red flags; exercise caution |
| 76–100 | Critical | 🔴 Red | Strong evidence of scam or manipulation |

## Red-Flag Codes

See [red-flag-codes.md](red-flag-codes.md) for the complete list of codes, explanation templates, and recommendation mappings.
