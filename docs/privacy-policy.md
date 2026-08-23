# SurakshaNet — Privacy Policy & Security Design

## Core Privacy Principles

### 1. No Login Required
The core product is fully functional without any sign-up, login, or personally identifying authentication. Only Firebase Anonymous Authentication is used, producing session tokens that cannot be traced back to a real identity.

### 2. No Permanent Citizen Content Storage
No table, collection, or bucket in the system permanently stores raw citizen-submitted text, images, audio, or video content. BigQuery stores only aggregated, non-personal pattern data. Firestore stores only anonymous session metadata and analysis result summaries.

### 3. 24-Hour Media Retention
All uploaded media (screenshots, images, audio, video) is stored in Cloud Storage with a lifecycle rule that automatically deletes objects after 24 hours. This rule is enforced at the infrastructure level by Google Cloud Storage, not by application code.

### 4. Advisory-Only System
The platform never takes automatic action on a user's behalf:
- Never auto-blocks payments
- Never auto-deletes messages
- Never auto-files police reports
- Every irreversible action requires explicit, separate consent captured at the API layer

### 5. Consent-Before-Report
Reporting requires TWO separate explicit confirmations:
1. `user_confirmed_scam: true` — User confirms the content is a scam
2. `consent_share_with_cybercrime_cell: true` — User consents to share with authorities

Both must be explicitly `true` before any data is written to the report tables. Missing or `false` values result in an immediate rejection.

### 6. No Raw Content in Logs
Structured logging never includes raw message text, image data, audio data, or video data. Only metadata (request ID, content type, latency, status) is logged.

### 7. Credentials Security
- All API keys stored in Google Secret Manager
- No credentials committed to version control
- `.gitignore` blocks credential file patterns
- Service accounts use minimum necessary permissions

## Data Flow Privacy Analysis

```
Citizen submits content
    │
    ▼
API Gateway receives content
    │ Content is processed in-memory only
    │ Media stored temporarily in Cloud Storage (24h TTL)
    │ Request metadata written to Firestore (no raw content)
    │
    ▼
AI services process content
    │ Content sent to Google AI APIs for analysis
    │ Content is NOT stored by this application after analysis
    │
    ▼
Result returned to citizen
    │ Result stored in Firestore (structured metadata, not raw content)
    │ Original content reference becomes invalid after 24h
    │
    ▼
Optional: Citizen reports scam
    │ Only with explicit dual consent
    │ Only content HASH, risk score, and region stored in BigQuery
    │ NO raw content stored in report
    │
    ▼
24 hours later: Cloud Storage deletes uploaded media
    │ Analysis result metadata persists
    │ Original content is gone
```

## Firebase Setup Instructions

### Step 1: Create Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click "Add project"
3. Link to your existing Google Cloud project (do NOT create a separate project)
4. Confirm the Firebase project ID matches your GCP project ID

### Step 2: Enable Anonymous Authentication
1. Go to Authentication → Sign-in method
2. Enable **Anonymous** provider only
3. Leave email, phone, and social providers DISABLED

### Step 3: Configure Firestore
1. Go to Firestore Database → Create database
2. Select **Production mode**
3. Choose region matching your Cloud Run deployment (e.g., `asia-south1`)
4. Apply security rules (deny all client-side access by default)

### Step 4: Configure Cloud Storage
1. Go to Storage → Get started
2. Use the same region as Firestore
3. Enable uniform bucket-level access
4. Keep public access prevention enabled
5. Add lifecycle rule: delete objects after 1 day

### Step 5: Get Configuration
1. Go to Project Settings → General
2. Copy Firebase configuration values
3. Store them in your `.env` file (never in source code)

## Security Audit Checklist

| Check | Status | Last Verified |
|-------|--------|---------------|
| Anonymous sessions only | ⬜ | |
| No PII in any database table | ⬜ | |
| 24h Cloud Storage lifecycle active | ⬜ | |
| No raw content in application logs | ⬜ | |
| Dual consent required for reports | ⬜ | |
| Credentials in Secret Manager only | ⬜ | |
| No credentials in git history | ⬜ | |
| Firestore security rules deny default access | ⬜ | |
| Cloud Storage public access prevented | ⬜ | |
| Service accounts have minimum permissions | ⬜ | |
