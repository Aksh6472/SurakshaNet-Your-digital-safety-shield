# SurakshaNet — Red-Flag Codes & Explanation Templates

## Red-Flag Code Registry

Every red flag returned by any pipeline uses a code from this fixed list. No free-text codes are allowed.

### Text Pipeline Codes (Phase 6)

| Code | Category | Description |
|------|----------|-------------|
| `URGENCY_LANGUAGE` | Manipulation | Message uses urgent time pressure |
| `IMPERSONATION_ATTEMPT` | Identity | Sender impersonates a known entity |
| `PAYMENT_REQUEST` | Financial | Requests money or payment details |
| `OTP_FRAUD` | Financial | Asks for OTP or verification code |
| `REWARD_SCAM` | Deception | Offers unsolicited prize or refund |
| `COURIER_SCAM` | Deception | Fake delivery/courier payment demand |
| `FAKE_SUPPORT` | Identity | Pretends to be customer support |
| `EMOTIONAL_MANIPULATION` | Manipulation | Uses fear, guilt, or sympathy |
| `CORPUS_MATCH` | Pattern | Matches known scam pattern in database |
| `SUSPICIOUS_LINK` | URL | Contains suspicious embedded URL |

### URL Pipeline Codes (Phase 7)

| Code | Category | Description |
|------|----------|-------------|
| `SAFE_BROWSING_MALICIOUS` | Threat | Flagged by Google Safe Browsing |
| `DOMAIN_MISMATCH` | Typosquat | Domain resembles a legitimate site |
| `BANK_DOMAIN_MISMATCH` | Typosquat | Domain resembles official bank domain |
| `GOV_DOMAIN_MISMATCH` | Typosquat | Domain resembles official government domain |
| `KNOWN_MALICIOUS_URL` | Reputation | Found in URL reputation database |

### Media Pipeline Codes (Phases 9-11)

| Code | Category | Description |
|------|----------|-------------|
| `DEEPFAKE_ARTIFACT` | Visual | Image/video shows manipulation artifacts |
| `LIGHTING_INCONSISTENCY` | Visual | Mismatched lighting/shadows detected |
| `COMPRESSION_ANOMALY` | Visual | Inconsistent compression around face |
| `BLENDING_ARTIFACT` | Visual | Unnatural facial blending seams |
| `VOICE_CLONE_DETECTED` | Audio | Voice shows synthetic generation signs |
| `LOW_QUALITY_INPUT` | Quality | Input quality too low for reliable analysis |

### Meta Codes

| Code | Category | Description |
|------|----------|-------------|
| `NO_FACE_DETECTED` | Info | No human face found (deepfake check skipped) |
| `PARTIAL_ANALYSIS` | Info | Some signals unavailable; treat with extra caution |

---

## Explanation Templates (English)

### Text Pipeline

**URGENCY_LANGUAGE:**
> "This message uses urgent time pressure to make you act without thinking. Legitimate organizations give you time to verify."

**IMPERSONATION_ATTEMPT:**
> "This message appears to impersonate a known organization or authority figure. Verify the sender's identity through official channels before responding."

**PAYMENT_REQUEST:**
> "This message asks you to send money or share payment details. Never share payment information through unverified messages."

**OTP_FRAUD:**
> "This message asks for an OTP or verification code. A legitimate bank, company, or government agency will never ask for your OTP over a call or message. Never share your OTP with anyone."

**REWARD_SCAM:**
> "This message claims you have won a prize, are eligible for a refund, or have been selected for a reward you did not apply for. Unsolicited rewards are a common scam technique."

**COURIER_SCAM:**
> "This message demands payment for a delivery or package. Verify any delivery directly through the official courier service app or website, not through links in messages."

**FAKE_SUPPORT:**
> "This message pretends to be from customer support. Real customer support will never ask for passwords, OTPs, or remote access to your device."

**EMOTIONAL_MANIPULATION:**
> "This message uses emotional pressure such as fear, guilt, or sympathy to push you into acting quickly. Take a moment to verify before responding."

### URL Pipeline

**DOMAIN_MISMATCH:**
> "The link '{suspicious_domain}' looks similar to the real '{legitimate_domain}' but is not the official website. This is a common trick called typosquatting."

**BANK_DOMAIN_MISMATCH:**
> "This link resembles the official website of '{institution_name}' but uses a different domain. To access your bank, type the official website address directly into your browser or call the number on the back of your bank card."

**GOV_DOMAIN_MISMATCH:**
> "This link resembles an official government website but uses a different domain. Access government services only through official .gov.in domains."

**SAFE_BROWSING_MALICIOUS:**
> "This link has been identified as dangerous by Google's security systems. Do not click or visit this website."

### Media Pipeline

**DEEPFAKE_ARTIFACT:**
> "This image/video shows signs of digital manipulation. The content may have been artificially altered or generated."

**VOICE_CLONE_DETECTED:**
> "The voice in this audio shows signs of being artificially generated or cloned. Even though the words may sound normal, the voice itself may not be real."

### Meta

**PARTIAL_ANALYSIS:**
> "Some analysis signals were not available for this check. This result is based on partial information and should be treated with extra caution."

**NO_FACE_DETECTED:**
> "No human face was found in this image, so deepfake analysis was not applicable. This does not mean the content is safe."

---

## Recommendation Mapping

| Recommended Action | Triggers | Template |
|-------------------|----------|----------|
| `do_not_click` | SAFE_BROWSING_MALICIOUS, BANK_DOMAIN_MISMATCH, GOV_DOMAIN_MISMATCH | "Do not click any links in this message." |
| `verify_official_channel` | IMPERSONATION_ATTEMPT, DOMAIN_MISMATCH, FAKE_SUPPORT | "Verify this through official channels before taking any action." |
| `never_share_otp` | OTP_FRAUD | "Never share your OTP with anyone. No legitimate service will ask for it." |
| `verify_delivery` | COURIER_SCAM | "Verify delivery status through the official courier app or website." |
| `ignore_reward` | REWARD_SCAM | "Ignore unsolicited prize or reward claims. Do not provide personal details." |
| `do_not_pay` | PAYMENT_REQUEST | "Do not make any payment based on this message alone." |
| `exercise_caution` | DEEPFAKE_ARTIFACT, VOICE_CLONE_DETECTED | "Exercise caution. The content shows signs of manipulation." |
| `no_action_needed` | (Low risk, no significant flags) | "No significant red flags were found, but always stay cautious online." |

---

## Hindi Templates (हिंदी)

**URGENCY_LANGUAGE:**
> "इस संदेश में जल्दबाज़ी का दबाव बनाया गया है ताकि आप बिना सोचे-समझे कार्रवाई करें। वैध संस्थाएँ आपको सत्यापित करने का समय देती हैं।"

**OTP_FRAUD:**
> "यह संदेश आपका OTP या सत्यापन कोड माँग रहा है। कोई भी वैध बैंक, कंपनी या सरकारी एजेंसी कभी भी कॉल या संदेश पर आपका OTP नहीं माँगेगी। अपना OTP किसी के साथ साझा न करें।"

**PAYMENT_REQUEST:**
> "यह संदेश आपसे पैसे भेजने या भुगतान विवरण साझा करने के लिए कह रहा है। असत्यापित संदेशों के माध्यम से कभी भी भुगतान जानकारी साझा न करें।"

---

## Tamil Templates (தமிழ்)

**URGENCY_LANGUAGE:**
> "இந்தச் செய்தி அவசரத்தை ஏற்படுத்தி, நீங்கள் யோசிக்காமல் செயல்பட வைக்கிறது। நம்பகமான நிறுவனங்கள் சரிபார்க்க உங்களுக்கு நேரம் தருகின்றன."

**OTP_FRAUD:**
> "இந்தச் செய்தி உங்கள் OTP அல்லது சரிபார்ப்புக் குறியீட்டைக் கேட்கிறது. எந்த வங்கியும், நிறுவனமும் அழைப்பு அல்லது செய்தி மூலம் OTP கேட்காது."

---

## Telugu Templates (తెలుగు)

**URGENCY_LANGUAGE:**
> "ఈ సందేశం మీరు ఆలోచించకుండా చర్య తీసుకునేలా ఆతురత పెడుతోంది. చట్టబద్ధమైన సంస్థలు ధృవీకరించడానికి మీకు సమయం ఇస్తాయి."

**OTP_FRAUD:**
> "ఈ సందేశం మీ OTP లేదా ధృవీకరణ కోడ్ అడుగుతోంది. ఏ బ్యాంకు, కంపెనీ లేదా ప్రభుత్వ సంస్థ ఫోన్ లేదా సందేశం ద్వారా OTP అడగదు."
