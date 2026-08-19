from typing import Tuple, Dict, Any, Optional

def classify_intent(message: str, role: str, memory_context: Dict[str, Any]) -> Tuple[str, float]:
    """
    Classifies natural language user intent across 11 Indian languages.
    Returns (intent_name, confidence_score).
    """
    msg = message.lower().strip()

    # 1. Greetings across 11 languages
    greetings = [
        "hi", "hello", "hey", "namaste", "good morning", "good afternoon",
        "नमस्ते", "வணக்கம்", "నమస్కారం", "नमस्कार", "নমস্কার", "નમસ્ਤੇ",
        "ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ", "ನಮಸ್ಕಾರ", "നമസ്കാരം", "سلام"
    ]
    if any(w in msg for w in greetings):
        if len(msg.split()) <= 4 and not any(k in msg for k in [
            "attendance", "absent", "present", "mark", "अटेंडेंस", "उपस्थिति",
            "வருகை", "హాజరు", "উপস্থিতি", "હાજરી", "ਹਾਜ਼ਰੀ", "ಹಾಜರಾತಿ", "ഹാജർ", "حاضری"
        ]):
            return "GREETING", 0.98

    # 2. Human Escalation Requests across languages
    teacher_escalations = [
        "talk to teacher", "speak to teacher", "contact teacher", "call teacher", "connect me to teacher",
        "teacher call", "teacher support", "टीचर से बात", "शिक्षक से बात", "ஆசிரியர்", "உపాధ్యాయుడు",
        "शिक्षक", "শিক্ষক", "શિક્ષક", "ਅਧਿਆਪਕ", "ಶಿಕ್ಷಕ", "അധ്യാപകൻ", "استاد"
    ]
    if any(p in msg for p in teacher_escalations) and any(k in msg for k in ["talk", "speak", "contact", "call", "connect", "बात", "பேசு", "మాట్లాడు", "બોલો", "ਗੱਲ", "ಮಾತನಾಡು", "സംസാരിക്കുക", "بات"]):
        return "REQUEST_TEACHER_SUPPORT", 0.96

    management_escalations = [
        "talk to management", "principal support", "contact management", "contact principal", "management call",
        "speak to principal", "प्रिंसिपल से बात", "प्रबंधन", "முதல்வர்", "ప్రిన్సిపాల్", "પ્રિન્સિપાલ", "ਪ੍ਰਿੰਸੀਪਲ", "ಪ್ರಾಂಶುಪಾಲರು", "پرنسپل"
    ]
    if any(p in msg for p in management_escalations):
        return "REQUEST_MANAGEMENT_SUPPORT", 0.96

    # 3. Analytics (Principal / Teacher action)
    analytics_keywords = [
        "overall attendance", "school attendance", "attendance analytics", "school level", "entire school",
        "class wise", "overall percentage", "कुल अटेंडेंस", "स्कूल की उपस्थिति", "பள்ளி வருகை",
        "పాఠశాల హాజరు", "शाळेची एकूण उपस्थिती", "স্কুলের উপস্থিতি", "શાળાની હાજરી", "ਸਕੂਲ ਦੀ ਹਾਜ਼ਰੀ",
        "ಶಾಲೆಯ ಹಾಜರಾತಿ", "സ്കൂൾ ഹാജർ", "اسکول کی حاضری"
    ]
    if any(p in msg for p in analytics_keywords):
        return "GET_SCHOOL_ATTENDANCE_ANALYTICS", 0.94

    # 4. Attendance Inquiry (Child / Own attendance) - Evaluated before marking unless explicit 'mark' verb present
    attendance_multilingual = [
        "attendance", "अटेंडेंस", "उपस्थिति", "हाज़िरी", "வருகை", "హాజరు",
        "उपस्थिती", "উপস্থিতি", "હાજરી", "ਹਾਜ਼ਰੀ", "ಹಾಜರಾತಿ", "ഹാജർ", "حاضری"
    ]
    is_attendance_query = any(k in msg for k in attendance_multilingual)

    mark_verbs = ["mark", "दर्ज", "பதிவு", "నమోదు", "नोंदवा", "চিহ্নিত", "માર્ક", "ਦਰਜ", "ಗುರುತಿಸಿ", "രേഖപ്പെടുത്തുക", "نشان دہی"]
    has_mark_verb = any(v in msg for v in mark_verbs)

    if is_attendance_query and not has_mark_verb:
        if any(p in msg for p in ["child", "son", "daughter", "aarav", "meera", "rahul", "my kid", "my child", "बच्चे", "बेटे", "बेटी", "குழந்தை", "పిల్లవాడు", "मूल", "সন্তান", "બાળક", "ਬੱਚਾ", "ಮಗು", "കുട്ടി", "بچہ"]) or role == "parent":
            if "recent" in msg or "last week" in msg or "trend" in msg:
                return "GET_RECENT_ATTENDANCE", 0.93
            return "GET_CHILD_ATTENDANCE", 0.95

        if any(p in msg for p in ["my attendance", "my percentage", "मेरी अटेंडेंस", "मेरी उपस्थिति", "என் வருகை", "నా హాజరు", "माझी उपस्थिती", "আমার উপস্থিতি", "મારી હાજરી", "ਮੇਰੀ ਹਾਜ਼ਰੀ", "ನನ್ನ ಹಾಜರಾತಿ", "എന്റെ ഹാജർ", "میری حاضری"]) or role == "student":
            return "GET_OWN_ATTENDANCE", 0.95

        if role == "parent":
            return "GET_CHILD_ATTENDANCE", 0.88
        elif role == "student":
            return "GET_OWN_ATTENDANCE", 0.88
        elif role in ["teacher", "principal"]:
            return "GET_SCHOOL_ATTENDANCE_ANALYTICS", 0.88

    # 5. Mark Attendance (Teacher action)
    if has_mark_verb or any(k in msg for k in ["mark as absent", "mark present", "mark absent", "अनुपस्थित", "गैरहाजिर", "வராதவர்", "గైరుహాజరు", "गैरहजर", "অনুপস্থিত", "ગેરહાજર", "ਗ਼ੈਰ-ਹਾਜ਼ਰ", "ഗൈരുഹാജരി", "غیر حاضر"]):
        return "MARK_ATTENDANCE", 0.95

    # 6. Follow Up queries
    follow_up_keywords = [
        "last month", "last week", "yesterday", "recent", "his attendance", "her attendance", "what about",
        "पिछले महीने", "पिछले हफ्ते", "கடந்த மாதம்", "గత నెల", "मागील महिना", "গত মাস", "છેલ્લા મહિને", "ਪਿਛਲੇ ਮਹੀਨੇ", "ಕಳೆದ ತಿಂಗಳು", "കഴിഞ്ഞ മാസം", "پچھلے مہینے"
    ]
    if any(p in msg for p in follow_up_keywords):
        if memory_context.get("last_intent"):
            return "FOLLOW_UP", 0.92

    # General school query
    if any(k in msg for k in ["subject", "class", "exam", "syllabus", "holiday", "timing", "school"]):
        return "GENERAL_SCHOOL_QUERY", 0.80

    return "UNKNOWN", 0.50
