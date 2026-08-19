import re
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

STUDENT_NAMES = ["aarav", "meera", "rahul", "ananya", "kabir"]

# Multi-lingual status mappings
ABSENT_SYNONYMS = ["absent", "अनुपस्थित", "गैरहाजिर", "வராதவர்", "గైరుహాజరు", "गैरहजर", "অনুপস্থিত", "ગેરહાજર", "ਗ਼ੈਰ-ਹਾਜ਼ਰ", "ಗೈರುಹಾಜರಿ", "അസാന്നിധ്യം", "غیر حاضر"]
PRESENT_SYNONYMS = ["present", "उपस्थित", "हाजिर", "வந்தவர்", "హాజరు", "हजर", "উপস্থিত", "હાજર", "ਹਾਜ਼ਰ", "ಹಾಜರು", "ഹാജർ", "حاضر"]
LATE_SYNONYMS = ["late", "विलंब", "தாமதம்", "అలస్యం", "उशीर", "দেরি", "મોડું", "ਦੇਰੀ", "ತಡವಾಗಿ", "വൈകി", "تاخیر"]

def extract_entities(message: str, memory_context: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Extracts structured entities (students, dates, statuses, metrics) from query across 11 Indian languages.
    Normalizes dates into standard format YYYY-MM-DD.
    """
    msg = message.lower().strip()
    entities: Dict[str, Any] = {}
    memory_context = memory_context or {}

    # 1. Extract Student Name or ID
    stu_id_match = re.search(r"\b(stu\d{3})\b", msg)
    if stu_id_match:
        entities["student_id"] = stu_id_match.group(1).upper()

    for name in STUDENT_NAMES:
        if name in msg:
            entities["student"] = name.capitalize()
            name_map = {"aarav": "STU001", "meera": "STU002", "rahul": "STU003", "ananya": "STU004", "kabir": "STU005"}
            entities["student_id"] = name_map[name]

    # Contextual resolution if student not in query
    if "student" not in entities and "student_id" not in entities:
        if any(p in msg for p in ["his", "her", "he", "she", "him", "my son", "my daughter", "my child", "मेरे बच्चे", "बेटे", "குழந்தை", "పిల్లవాడు", "मूल", "সন্তান", "બાળક", "ਬੱਚਾ", "ಮಗು", "കുട്ടി", "بچہ"]):
            if "student" in memory_context:
                entities["student"] = memory_context["student"]
            if "student_id" in memory_context:
                entities["student_id"] = memory_context["student_id"]

    # 2. Extract Status
    if any(w in msg for w in ABSENT_SYNONYMS):
        entities["status"] = "absent"
    elif any(w in msg for w in PRESENT_SYNONYMS):
        entities["status"] = "present"
    elif any(w in msg for w in LATE_SYNONYMS):
        entities["status"] = "late"

    # 3. Extract Dates & Timeframes
    if any(w in msg for w in ["today", "आज", "இன்று", "ఈరోజు", "आज", "আজ", "આજે", "ਅੱਜ", "ಇಂದು", "ഇന്ന്", "آج"]):
        entities["date"] = datetime.now().strftime("%Y-%m-%d")
        entities["timeframe"] = "today"
    elif any(w in msg for w in ["yesterday", "कल", "நேற்று", "నిన్న", "काल", "গতকাল", "ગઈકાલે", "ਕੱਲ੍ਹ", "ನಿನ್ನೆ", "ഇന്നലെ", "کل"]):
        entities["date"] = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        entities["timeframe"] = "yesterday"
    elif any(w in msg for w in ["last week", "पिछले हफ्ते", "கடந்த வாரம்", "గత వారం", "मागील आठवडा", "গত সপ্তাহ", "છેલ્લા અઠવાડિયે", "ਪਿਛਲੇ ਹਫ਼ਤੇ", "ಕಳೆದ ವಾರ", "കഴിഞ്ഞ ആഴ്ച", "پچھلے ہفتے"]):
        entities["timeframe"] = "last_week"
    elif any(w in msg for w in ["last month", "पिछले महीने", "கடந்த மாதம்", "గత నెల", "मागील महिना", "গত মাস", "છેલ્લા મહિને", "ਪਿਛਲੇ ਮਹੀਨੇ", "ಕಳೆದ ತಿಂಗಳು", "കഴിഞ്ഞ മാസം", "پچھلے مہینے"]):
        entities["timeframe"] = "last_month"

    # 4. Metric / Relationship
    if any(w in msg for w in ["child", "son", "daughter", "बच्चे", "बेटे", "बेटी"]):
        entities["relationship"] = "child"

    if any(w in msg for w in ["attendance", "अटेंडेंस", "उपस्थिति", "हाज़िरी", "வருகை", "హాజరు", "उपस्थिती", "উপস্থিতি", "હાજરી", "ਹਾਜ਼ਰੀ", "ಹಾಜರಾತಿ", "ഹാജർ", "حاضری"]):
        entities["metric"] = "attendance"

    return entities
