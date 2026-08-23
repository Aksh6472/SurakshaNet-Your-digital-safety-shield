"""
SurakshaNet — Explanation Templates
Human-reviewed, localized templates for every red-flag code.
Safety-critical text: NEVER generated through live translation.
Ref: Phase 13 Steps 13.2–13.7, Phase 14 Step 14.3
"""

from backend.data.red_flag_codes import *
from backend.data.recommendation_map import *

# ============================================================
# RED-FLAG EXPLANATION TEMPLATES
# Key: (code, language) → template string
# Templates with {placeholders} are filled by the response composer
# ============================================================
EXPLANATION_TEMPLATES = {
    # --- ENGLISH ---
    (URGENCY_LANGUAGE, "en"): "This message uses urgent time pressure to make you act without thinking. Legitimate organizations give you time to verify.",
    (IMPERSONATION_ATTEMPT, "en"): "This message appears to impersonate a known organization or authority figure. Verify the sender's identity through official channels before responding.",
    (PAYMENT_REQUEST, "en"): "This message asks you to send money or share payment details. Never share payment information through unverified messages.",
    (OTP_FRAUD, "en"): "This message asks for an OTP or verification code. A legitimate bank, company, or government agency will never ask for your OTP over a call or message. Never share your OTP with anyone.",
    (REWARD_SCAM, "en"): "This message claims you have won a prize, are eligible for a refund, or have been selected for a reward you did not apply for. Unsolicited rewards are a common scam technique.",
    (COURIER_SCAM, "en"): "This message demands payment for a delivery or package. Verify any delivery directly through the official courier service app or website, not through links in messages.",
    (FAKE_SUPPORT, "en"): "This message pretends to be from customer support. Real customer support will never ask for passwords, OTPs, or remote access to your device.",
    (EMOTIONAL_MANIPULATION, "en"): "This message uses emotional pressure such as fear, guilt, or sympathy to push you into acting quickly. Take a moment to verify before responding.",
    (CORPUS_MATCH, "en"): "This message matches a known scam pattern previously reported by other citizens.",
    (SUSPICIOUS_LINK, "en"): "This message contains a suspicious link that may lead to a harmful website.",
    (SAFE_BROWSING_MALICIOUS, "en"): "This link has been identified as dangerous by Google's security systems. Do not click or visit this website.",
    (DOMAIN_MISMATCH, "en"): "The link '{suspicious_domain}' looks similar to the real '{legitimate_domain}' but is not the official website. This is a common trick called typosquatting.",
    (BANK_DOMAIN_MISMATCH, "en"): "This link resembles the official website of '{institution_name}' but uses a different domain. To access your bank, type the official website address directly into your browser or call the number on the back of your bank card.",
    (GOV_DOMAIN_MISMATCH, "en"): "This link resembles an official government website but uses a different domain. Access government services only through official .gov.in domains.",
    (KNOWN_MALICIOUS_URL, "en"): "This domain has been previously identified as malicious in our threat database.",
    (DEEPFAKE_ARTIFACT, "en"): "This image or video shows signs of digital manipulation. The content may have been artificially altered or generated.",
    (LIGHTING_INCONSISTENCY, "en"): "The lighting and shadows in this image appear inconsistent, which can indicate digital manipulation.",
    (COMPRESSION_ANOMALY, "en"): "This image shows unusual compression patterns around the face area, which can indicate digital editing.",
    (BLENDING_ARTIFACT, "en"): "The edges around the face in this image show unnatural blending, which can indicate a face swap.",
    (VOICE_CLONE_DETECTED, "en"): "The voice in this audio shows signs of being artificially generated or cloned. Even though the words may sound normal, the voice itself may not be real.",
    (LOW_QUALITY_INPUT, "en"): "The quality of the submitted content was too low for a fully confident analysis. The result should be treated with extra caution.",
    (NO_FACE_DETECTED, "en"): "No human face was found in this image, so deepfake analysis was not applicable. This does not mean the content is safe.",
    (PARTIAL_ANALYSIS, "en"): "Some analysis signals were not available for this check. This result is based on partial information and should be treated with extra caution.",

    # --- HINDI ---
    (URGENCY_LANGUAGE, "hi"): "इस संदेश में जल्दबाज़ी का दबाव बनाया गया है ताकि आप बिना सोचे-समझे कार्रवाई करें। वैध संस्थाएँ आपको सत्यापित करने का समय देती हैं।",
    (IMPERSONATION_ATTEMPT, "hi"): "यह संदेश किसी ज्ञात संगठन या अधिकारी का रूप धारण करता प्रतीत होता है। जवाब देने से पहले आधिकारिक चैनलों से भेजने वाले की पहचान सत्यापित करें।",
    (PAYMENT_REQUEST, "hi"): "यह संदेश आपसे पैसे भेजने या भुगतान विवरण साझा करने के लिए कह रहा है। असत्यापित संदेशों के माध्यम से कभी भी भुगतान जानकारी साझा न करें।",
    (OTP_FRAUD, "hi"): "यह संदेश आपका OTP या सत्यापन कोड माँग रहा है। कोई भी वैध बैंक, कंपनी या सरकारी एजेंसी कभी भी कॉल या संदेश पर आपका OTP नहीं माँगेगी। अपना OTP किसी के साथ साझा न करें।",
    (REWARD_SCAM, "hi"): "यह संदेश दावा करता है कि आपने एक पुरस्कार जीता है या आप किसी रिफंड के लिए पात्र हैं। अनचाहे पुरस्कार एक आम धोखाधड़ी तकनीक है।",
    (COURIER_SCAM, "hi"): "यह संदेश एक डिलीवरी या पैकेज के लिए भुगतान की माँग करता है। किसी भी डिलीवरी को सीधे आधिकारिक कूरियर सेवा ऐप या वेबसाइट के माध्यम से सत्यापित करें।",
    (FAKE_SUPPORT, "hi"): "यह संदेश ग्राहक सहायता से होने का दिखावा करता है। असली ग्राहक सहायता कभी पासवर्ड, OTP या आपके डिवाइस तक रिमोट एक्सेस नहीं माँगेगी।",
    (EMOTIONAL_MANIPULATION, "hi"): "यह संदेश डर, अपराधबोध या सहानुभूति जैसे भावनात्मक दबाव का उपयोग करता है। जवाब देने से पहले सत्यापित करने के लिए एक पल रुकें।",
    (SAFE_BROWSING_MALICIOUS, "hi"): "इस लिंक को Google की सुरक्षा प्रणालियों द्वारा खतरनाक के रूप में पहचाना गया है। इस वेबसाइट पर क्लिक न करें या न जाएँ।",
    (DEEPFAKE_ARTIFACT, "hi"): "इस छवि या वीडियो में डिजिटल हेरफेर के संकेत दिखाई देते हैं। सामग्री को कृत्रिम रूप से बदला या उत्पन्न किया गया हो सकता है।",
    (VOICE_CLONE_DETECTED, "hi"): "इस ऑडियो में आवाज़ कृत्रिम रूप से उत्पन्न या क्लोन किए जाने के संकेत दिखाती है। भले ही शब्द सामान्य लगें, आवाज़ असली नहीं हो सकती।",
    (PARTIAL_ANALYSIS, "hi"): "इस जाँच के लिए कुछ विश्लेषण संकेत उपलब्ध नहीं थे। यह परिणाम आंशिक जानकारी पर आधारित है और इसे अतिरिक्त सावधानी से लेना चाहिए।",

    # --- TAMIL ---
    (URGENCY_LANGUAGE, "ta"): "இந்தச் செய்தி அவசரத்தை ஏற்படுத்தி, நீங்கள் யோசிக்காமல் செயல்பட வைக்கிறது। நம்பகமான நிறுவனங்கள் சரிபார்க்க உங்களுக்கு நேரம் தருகின்றன.",
    (OTP_FRAUD, "ta"): "இந்தச் செய்தி உங்கள் OTP அல்லது சரிபார்ப்புக் குறியீட்டைக் கேட்கிறது। எந்த வங்கியும், நிறுவனமும் அழைப்பு அல்லது செய்தி மூலம் OTP கேட்காது.",
    (PAYMENT_REQUEST, "ta"): "இந்தச் செய்தி பணம் அனுப்பவோ அல்லது பணம் செலுத்தும் விவரங்களைப் பகிரவோ கேட்கிறது. சரிபார்க்கப்படாத செய்திகள் மூலம் பணம் செலுத்தும் தகவல்களை ஒருபோதும் பகிர வேண்டாம்.",
    (SAFE_BROWSING_MALICIOUS, "ta"): "இந்த இணைப்பு Google-ன் பாதுகாப்பு அமைப்புகளால் ஆபத்தானது என அடையாளம் காணப்பட்டுள்ளது. இந்த வலைத்தளத்தைக் கிளிக் செய்யவோ பார்வையிடவோ வேண்டாம்.",

    # --- TELUGU ---
    (URGENCY_LANGUAGE, "te"): "ఈ సందేశం మీరు ఆలోచించకుండా చర్య తీసుకునేలా ఆతురత పెడుతోంది. చట్టబద్ధమైన సంస్థలు ధృవీకరించడానికి మీకు సమయం ఇస్తాయి.",
    (OTP_FRAUD, "te"): "ఈ సందేశం మీ OTP లేదా ధృవీకరణ కోడ్ అడుగుతోంది. ఏ బ్యాంకు, కంపెనీ లేదా ప్రభుత్వ సంస్థ ఫోన్ లేదా సందేశం ద్వారా OTP అడగదు.",
    (PAYMENT_REQUEST, "te"): "ఈ సందేశం డబ్బు పంపమని లేదా చెల్లింపు వివరాలు పంచుకోమని అడుగుతోంది. ధృవీకరించని సందేశాల ద్వారా చెల్లింపు సమాచారాన్ని ఎప్పుడూ పంచుకోకండి.",
    (SAFE_BROWSING_MALICIOUS, "te"): "ఈ లింక్ Google భద్రతా వ్యవస్థల ద్వారా ప్రమాదకరంగా గుర్తించబడింది. ఈ వెబ్‌సైట్‌ను క్లిక్ చేయవద్దు.",
}

# ============================================================
# RECOMMENDATION TEMPLATES
# Key: (action, language) → template string
# ============================================================
RECOMMENDATION_TEMPLATES = {
    (DO_NOT_CLICK, "en"): "Do not click any links in this message. If you need to visit a website, type the address directly into your browser.",
    (VERIFY_OFFICIAL_CHANNEL, "en"): "Verify this through official channels before taking any action. Contact the organization directly using a phone number or website you already know and trust.",
    (NEVER_SHARE_OTP, "en"): "Never share your OTP with anyone. No legitimate bank, company, or government service will ever ask for your OTP over a call, message, or email.",
    (VERIFY_DELIVERY, "en"): "Verify the delivery status directly through the official courier service app or website. Do not use any link provided in this message.",
    (IGNORE_REWARD, "en"): "Ignore unsolicited prize or reward claims. Do not provide personal details or make any payment to claim a reward you did not apply for.",
    (DO_NOT_PAY, "en"): "Do not make any payment based on this message alone. Verify the request independently through official channels first.",
    (EXERCISE_CAUTION, "en"): "Exercise caution with this content. The analysis found signs that suggest it may not be authentic.",
    (NO_ACTION_NEEDED, "en"): "No significant red flags were found, but always stay cautious with unsolicited messages and calls.",

    (DO_NOT_CLICK, "hi"): "इस संदेश में किसी भी लिंक पर क्लिक न करें। यदि आपको किसी वेबसाइट पर जाना है, तो पता सीधे अपने ब्राउज़र में टाइप करें।",
    (VERIFY_OFFICIAL_CHANNEL, "hi"): "कोई भी कार्रवाई करने से पहले आधिकारिक चैनलों के माध्यम से इसे सत्यापित करें।",
    (NEVER_SHARE_OTP, "hi"): "अपना OTP कभी किसी के साथ साझा न करें। कोई भी वैध बैंक, कंपनी या सरकारी सेवा कभी भी कॉल या संदेश पर आपका OTP नहीं माँगेगी।",
    (DO_NOT_PAY, "hi"): "केवल इस संदेश के आधार पर कोई भुगतान न करें। पहले स्वतंत्र रूप से आधिकारिक चैनलों के माध्यम से अनुरोध सत्यापित करें।",
    (EXERCISE_CAUTION, "hi"): "इस सामग्री के साथ सावधानी बरतें। विश्लेषण में ऐसे संकेत मिले हैं जो बताते हैं कि यह प्रामाणिक नहीं हो सकती।",
    (NO_ACTION_NEEDED, "hi"): "कोई महत्वपूर्ण खतरे का संकेत नहीं मिला, लेकिन अनचाहे संदेशों और कॉल के साथ हमेशा सतर्क रहें।",

    (DO_NOT_CLICK, "ta"): "இந்தச் செய்தியில் உள்ள எந்த இணைப்பையும் கிளிக் செய்ய வேண்டாம்.",
    (NEVER_SHARE_OTP, "ta"): "உங்கள் OTP-ஐ யாருடனும் பகிர வேண்டாம்.",
    (NO_ACTION_NEEDED, "ta"): "குறிப்பிடத்தக்க அபாயக் குறிகள் எதுவும் கண்டறியப்படவில்லை.",

    (DO_NOT_CLICK, "te"): "ఈ సందేశంలో ఏ లింక్‌పైనా క్లిక్ చేయకండి.",
    (NEVER_SHARE_OTP, "te"): "మీ OTP ను ఎవరితోనూ పంచుకోకండి.",
    (NO_ACTION_NEEDED, "te"): "ముఖ్యమైన ప్రమాద సంకేతాలు కనుగొనబడలేదు.",
}

# ============================================================
# VERDICT TEMPLATES
# ============================================================
VERDICT_TEMPLATES = {
    ("Low", "en"): "No significant red flags were found in this content. However, no analysis can guarantee absolute safety — always stay cautious with unsolicited messages.",
    ("Medium", "en"): "Some concerning patterns were found. We recommend verifying this content independently before taking any action.",
    ("High", "en"): "Multiple red flags were detected. This content shows strong signs of being a scam or manipulation attempt.",
    ("Critical", "en"): "This content shows very strong evidence of being a scam or manipulation. Exercise extreme caution.",
    ("partial_degraded", "en"): "Only some analysis signals were available for this check. This result is based on partial information and should be treated with extra caution.",

    ("Low", "hi"): "इस सामग्री में कोई महत्वपूर्ण खतरे का संकेत नहीं मिला। हालाँकि, कोई भी विश्लेषण पूर्ण सुरक्षा की गारंटी नहीं दे सकता।",
    ("Medium", "hi"): "कुछ चिंताजनक पैटर्न पाए गए। हम कोई भी कार्रवाई करने से पहले स्वतंत्र रूप से इस सामग्री को सत्यापित करने की सलाह देते हैं।",
    ("High", "hi"): "कई खतरे के संकेत पाए गए। यह सामग्री धोखाधड़ी या हेरफेर के मजबूत संकेत दिखाती है।",
    ("Critical", "hi"): "यह सामग्री धोखाधड़ी होने के बहुत मजबूत प्रमाण दिखाती है। अत्यधिक सावधानी बरतें।",
}


def get_explanation(code: str, language: str, detail: dict = None) -> str:
    """
    Get the human-reviewed explanation template for a red-flag code.
    Falls back to English if the specific language template is not available.
    """
    template = EXPLANATION_TEMPLATES.get(
        (code, language),
        EXPLANATION_TEMPLATES.get((code, "en"), f"A concern was identified: {code}")
    )

    # Fill in placeholders from detail dict
    if detail and isinstance(detail, dict):
        try:
            template = template.format(**detail)
        except KeyError:
            pass  # If placeholder not in detail, leave template as-is

    return template


def get_recommendation(action: str, language: str) -> str:
    """
    Get the recommendation template for an action in the specified language.
    Falls back to English if the specific language template is not available.
    """
    return RECOMMENDATION_TEMPLATES.get(
        (action, language),
        RECOMMENDATION_TEMPLATES.get((action, "en"), "Exercise caution with this content.")
    )


def get_verdict_text(verdict: str, language: str) -> str:
    """Get the verdict-level explanation text."""
    return VERDICT_TEMPLATES.get(
        (verdict, language),
        VERDICT_TEMPLATES.get((verdict, "en"), "")
    )
