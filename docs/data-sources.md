# SurakshaNet — Data Sources

## Source Registry

| Source | Purpose | Type | License/Access | Known Limitations |
|--------|---------|------|----------------|-------------------|
| PhishTank | URL phishing patterns | URL feed | Free, community-verified | English-centric; may lag on India-specific domains |
| OpenPhish | Real-time phishing URLs | URL feed | Free feed available | Smaller than PhishTank; complementary coverage |
| CERT-In Advisories | Indian scam campaign patterns | Advisory text | Public government advisories | Manual collection; unstructured format |
| DFDC (Deepfake Detection Challenge) | Video deepfake training/eval | Video dataset | Facebook Research license | Primarily Western faces; limited Indian representation |
| FaceForensics++ | Video manipulation benchmarks | Video dataset | Academic request process | Multiple manipulation methods; may skew toward specific techniques |
| Celeb-DF | Celebrity deepfake detection | Video dataset | Academic access | Celebrity-focused; may not represent everyday manipulation |
| ASVspoof | Voice anti-spoofing | Audio dataset | Public benchmark | English-dominant; limited Indian language/accent coverage |
| Synthetic UPI Scam Dataset | Indian payment scam patterns | Text (synthetic) | Self-created, labeled synthetic | Not real citizen data; modeled on RBI/NPCI advisories |

## Dataset Processing Pipeline

```
Raw (immutable) → Cleaned (deduplicated) → Processed (formatted for pipelines)
```

### Rules
1. Raw datasets are **never modified** after download
2. Deduplication uses hash-based exact-match comparison
3. Labels are standardized to a shared vocabulary across all sources
4. Processed outputs match the exact format expected by each AI pipeline

## Label Standardization

| Original Label (various sources) | Standardized Label |
|----------------------------------|--------------------|
| phishing, phish, phishing_url | `phishing` |
| deepfake, manipulated, fake | `manipulated` |
| real, genuine, original | `genuine` |
| spoofed, synthetic, cloned | `spoofed` |
| bonafide, real_speech | `genuine_speech` |

## Known Limitations

1. **Western bias in deepfake datasets**: DFDC, FaceForensics++, and Celeb-DF contain predominantly Western faces, which may reduce deepfake detection accuracy on South Asian faces
2. **English bias in ASVspoof**: Voice anti-spoofing benchmarks are English-dominant, potentially affecting accuracy on Hindi, Tamil, and Telugu speech
3. **Synthetic scam dataset**: UPI scam examples are hand-authored based on public advisories, not real intercepted messages
4. **Balance**: Video datasets may have uneven distribution across manipulation techniques

## Seed Data Files

| File | Target Table | Records | Description |
|------|-------------|---------|-------------|
| `data/seeds/scam_corpus_seed.csv` | BigQuery `scam_corpus` | ~100 | Known scam patterns from public sources |
| `data/seeds/url_reputation_seed.csv` | BigQuery `url_reputation` | ~200 | Known malicious domain hashes |
| `data/seeds/official_domains.csv` | BigQuery `official_domains` | ~50 | Curated legitimate Indian bank/gov domains |
| `data/synthetic/upi_scam_examples.json` | Gemini few-shot prompts | ~50 | Synthetic scam messages for prompt engineering |
