import os
import json
import requests
from typing import Dict, Any, Optional, List
from app.config import LLM_API_KEY, LLM_PROVIDER

# Multi-lingual translations dictionary for natural fallback response generation
MULTILINGUAL_TEMPLATES = {
    "English": {
        "greeting": "Hello! I am XYZ AI, your digital school assistant. How can I assist you today?",
        "clarification_student": "Which student's attendance would you like me to check?",
        "clarification_status": "Would you like me to mark the student as 'present', 'absent', or 'late'?",
        "denied": "For security and privacy compliance, this request cannot be completed. {reason}"
    },
    "Hindi": {
        "greeting": "नमस्ते! मैं XYZ AI स्कूल असिस्टेंट हूँ। आज मैं आपकी क्या सहायता कर सकता हूँ?",
        "attendance_student": "आपकी वर्तमान उपस्थिति {percentage}% है। (कक्षा: {class_name})",
        "attendance_child": "आपके बच्चे {student_name} की वर्तमान उपस्थिति {percentage}% है।",
        "attendance_marked": "सफलतापूर्वक {student_name} को {date} के लिए '{status}' के रूप में दर्ज किया गया है। वर्तमान उपस्थिति: {percentage}%।",
        "school_analytics": "स्कूल की कुल उपस्थिति {overall}% है। कुल छात्र: {total}।",
        "support_created": "आपका सहायता अनुरोध ({request_id}) दर्ज कर लिया गया है।",
        "clarification_student": "आप किस छात्र की उपस्थिति की जांच करना चाहते हैं?",
        "clarification_status": "क्या आप छात्र को 'उपस्थित' (present) या 'अनुपस्थित' (absent) दर्ज करना चाहते हैं?",
        "denied": "सुरक्षा और गोपनीयता नियमों के कारण यह अनुरोध अस्वीकृत कर दिया गया है। {reason}"
    },
    "Tamil": {
        "greeting": "வணக்கம்! நான் XYZ AI பள்ளி உதவியாளர். இன்று உங்களுக்கு எவ்வாறு உதவ முடியும்?",
        "attendance_student": "உங்கள் தற்போதைய வருகை சதவீதம் {percentage}%. (வகுப்பு: {class_name})",
        "attendance_child": "உங்கள் குழந்தை {student_name}-ன் தற்போதைய வருகை {percentage}%.",
        "attendance_marked": "{student_name} {date} அன்று '{status}' என வெற்றிகரமாக பதிவு செய்யப்பட்டது.",
        "school_analytics": "பள்ளியின் ஒட்டுமொத்த வருகை {overall}%. மொத்த மாணவர்கள்: {total}.",
        "support_created": "உங்கள் உதவி கோரிக்கை ({request_id}) சமர்ப்பிக்கப்பட்டது.",
        "clarification_student": "எந்த மாணவரின் வருகையைப் பார்க்க விரும்புகிறீர்கள்?",
        "denied": "பாதுகாப்பு விதிகள் காரணமாக இந்த கோரிக்கை நிராகரிக்கப்பட்டது. {reason}"
    },
    "Telugu": {
        "greeting": "నమస్కారం! నేను XYZ AI పాఠశాల సహాయకుడిని. ఈరోజు నేను మీకు ఏ విధంగా సహాయం చేయగలను?",
        "attendance_student": "మీ ప్రస్తుత హాజరు శాతం {percentage}%. (తరగతి: {class_name})",
        "attendance_child": "మీ బిడ్డ {student_name} ప్రస్తుత హాజరు {percentage}%.",
        "attendance_marked": "{student_name} కు {date} తేదీన '{status}' గా నమోదు చేయబడింది.",
        "school_analytics": "పాఠశాల మొత్తం హాజరు {overall}%. మొత్తం విద్యార్థులు: {total}.",
        "support_created": "మీ మద్దతు అభ్యర్థన ({request_id}) నమోదైంది.",
        "clarification_student": "మీరు ఏ విద్యార్థి హాజరు చూడాలనుకుంటున్నారు?",
        "denied": "భద్రతా నియమాల వల్ల ఈ అభ్యర్థన తిరస్కరించబడింది. {reason}"
    },
    "Marathi": {
        "greeting": "नमस्कार! मी XYZ AI शाळा सहाय्यक आहे. आज मी तुम्हाला कशी मदत करू शकतो?",
        "attendance_student": "तुमची सध्याची उपस्थिती {percentage}% आहे. (इयत्ता: {class_name})",
        "attendance_child": "तुमचे मूल {student_name} याची सध्याची उपस्थिती {percentage}% आहे.",
        "attendance_marked": "{student_name} ची {date} साठी '{status}' म्हणून नोंद झाली आहे.",
        "school_analytics": "शाळेची एकूण उपस्थिती {overall}% आहे. एकूण विद्यार्थी: {total}.",
        "support_created": "तुमचा अर्ज ({request_id}) नोंदवला गेला आहे.",
        "clarification_student": "तुम्हाला कोणत्या विद्यार्थ्याची उपस्थिती तपासायची आहे?",
        "denied": "सुरक्षा कारणास्तव ही विनंती नाकारली गेली आहे. {reason}"
    },
    "Bengali": {
        "greeting": "নমস্কার! আমি XYZ AI স্কুল অ্যাসিস্ট্যান্ট। আজ আমি আপনাকে কীভাবে সাহায্য করতে পারি?",
        "attendance_student": "আপনার বর্তমান উপস্থিতি {percentage}%। (শ্রেণী: {class_name})",
        "attendance_child": "আপনার সন্তান {student_name}-এর বর্তমান উপস্থিতি {percentage}%।",
        "attendance_marked": "{student_name}-কে {date}-এর জন্য '{status}' হিসেবে চিহ্নিত করা হয়েছে।",
        "school_analytics": "স্কুলের সার্বিক উপস্থিতি {overall}%। মোট ছাত্রছাত্রী: {total}।",
        "support_created": "আপনার অনুরোধ ({request_id}) জমা দেওয়া হয়েছে।",
        "clarification_student": "আপনি কোন শিক্ষার্থীর উপস্থিতি দেখতে চান?",
        "denied": "নিরাপত্তা নীতি অনুসারে এই অনুরোধটি প্রত্যাখ্যান করা হয়েছে। {reason}"
    },
    "Gujarati": {
        "greeting": "નમસ્તે! હું XYZ AI સ્કૂલ અસિસ્ટન્ટ છું. આજે હું તમને કેવી રીતે મદદ કરી શકું?",
        "attendance_student": "તમારી વર્તમાન હાજરી {percentage}% છે. (ધોરણ: {class_name})",
        "attendance_child": "તમારા બાળક {student_name} ની વર્તમાન હાજરી {percentage}% છે.",
        "attendance_marked": "{student_name} ને {date} માટે '{status}' તરીકે માર્ક કરવામાં આવ્યા છે.",
        "school_analytics": "શાળાની એકંદર હાજરી {overall}% છે. કુલ વિદ્યાર્થીઓ: {total}.",
        "support_created": "તમારી વિનંતી ({request_id}) નોંધવામાં આવી છે.",
        "clarification_student": "તમે કયા વિદ્યાર્થીની હાજરી તપાસવા માંગો છો?",
        "denied": "સુરક્ષા કારણોસર આ વિનંતી અસ્વીકારવામાં આવી છે. {reason}"
    },
    "Punjabi": {
        "greeting": "ਸਤਿ ਸ਼੍ਰੀ ਅਕਾਲ! ਮੈਂ XYZ AI ਸਕੂਲ ਸਹਾਇਕ ਹਾਂ। ਅੱਜ ਮੈਂ ਤੁਹਾਡੀ ਕੀ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?",
        "attendance_student": "ਤੁਹਾਡੀ ਮੌਜੂਦਾ ਹਾਜ਼ਰੀ {percentage}% ਹੈ। (ਜਮਾਤ: {class_name})",
        "attendance_child": "ਤੁਹਾਡੇ ਬੱਚੇ {student_name} ਦੀ ਮੌਜੂਦਾ ਹਾਜ਼ਰੀ {percentage}% ਹੈ।",
        "attendance_marked": "{student_name} ਨੂੰ {date} ਲਈ '{status}' ਵਜੋਂ ਦਰਜ ਕੀਤਾ ਗਿਆ ਹੈ।",
        "school_analytics": "ਸਕੂਲ ਦੀ ਕੁੱਲ ਹਾਜ਼ਰੀ {overall}% ਹੈ। ਕੁੱਲ ਵਿਦਿਆਰਥੀ: {total}।",
        "support_created": "ਤੁਹਾਡੀ ਬੇਨਤੀ ({request_id}) ਦਰਜ ਕਰ ਲਈ ਗਈ ਹੈ।",
        "clarification_student": "ਤੁਸੀਂ ਕਿਸ ਵਿਦਿਆਰਥੀ ਦੀ ਹਾਜ਼ਰੀ ਵੇਖਣਾ ਚਾਹੁੰਦੇ ਹੋ?",
        "denied": "ਸੁਰੱਖਿਆ ਨਿਯਮਾਂ ਦੇ ਕਾਰਨ ਇਹ ਬੇਨਤੀ ਰੱਦ ਕਰ ਦਿੱਤੀ ਗਈ ਹੈ। {reason}"
    },
    "Kannada": {
        "greeting": "ನಮಸ್ಕಾರ! ನಾನು XYZ AI ಶಾಲಾ ಸಹಾಯಕ. ಇಂದು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಲಿ?",
        "attendance_student": "ನಿಮ್ಮ ಪ್ರಸ್ತುತ ಹಾಜರಾತಿ {percentage}%. (ತರಗತಿ: {class_name})",
        "attendance_child": "ನಿಮ್ಮ ಮಗು {student_name} ನ ಪ್ರಸ್ತುತ ಹಾಜರಾತಿ {percentage}%.",
        "attendance_marked": "{student_name} ಅವರನ್ನು {date} ಗೆ '{status}' ಎಂದು ಗುರುತಿಸಲಾಗಿದೆ.",
        "school_analytics": "ಶಾಲೆಯ ಒಟ್ಟು ಹಾಜರಾತಿ {overall}%. ಒಟ್ಟು ವಿದ್ಯಾರ್ಥಿಗಳು: {total}.",
        "support_created": "ನಿಮ್ಮ ಕೋರಿಕೆ ({request_id}) ದಾಖಲಾಗಿದೆ.",
        "clarification_student": "ನೀವು ಯಾವ ವಿದ್ಯಾರ್ಥಿಯ ಹಾಜರಾತಿಯನ್ನು ಪರಿಶೀಲಿಸಲು ಬಯಸುತ್ತೀರಿ?",
        "denied": "ಸುರಕ್ಷತಾ ನಿಯಮಗಳಿಂದ ಈ ಕೋರಿಕೆಯನ್ನು ತಿರಸ್ಕರಿಸಲಾಗಿದೆ. {reason}"
    },
    "Malayalam": {
        "greeting": "നമസ്കാരം! ഞാൻ XYZ AI സ്കൂൾ അസിസ്റ്റന്റാണ്. ഇന്ന് ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കണം?",
        "attendance_student": "നിങ്ങളുടെ നിലവിലെ ഹാജർ {percentage}% ആണ്. (ക്ലാസ്: {class_name})",
        "attendance_child": "നിങ്ങളുടെ കുട്ടി {student_name}-ന്റെ നിലവിലെ ഹാജർ {percentage}% ആണ്.",
        "attendance_marked": "{student_name}-നെ {date}-ലേക്ക് '{status}' ആയി രേഖപ്പെടുത്തി.",
        "school_analytics": "സ്കൂളിന്റെ ആകെ ഹാജർ {overall}% ആണ്. ആകെ വിദ്യാർത്ഥികൾ: {total}.",
        "support_created": "നിങ്ങളുടെ അഭ്യർത്ഥന ({request_id}) രേഖപ്പെടുത്തി.",
        "clarification_student": "ഏത് വിദ്യാർത്ഥിയുടെ ഹാജർ വിവരമാണ് പരിശോധിക്കേണ്ടത്?",
        "denied": "സുരക്ഷാ കാരണങ്ങളാൽ ഈ അഭ്യർത്ഥന നിരസിക്കപ്പെട്ടു. {reason}"
    },
    "Urdu": {
        "greeting": "سلام! میں XYZ AI اسکول اسسٹنٹ ہوں۔ آج میں آپ کی کیا مدد کر سکتا ہوں؟",
        "attendance_student": "آپ کی موجودہ حاضری {percentage}% ہے۔ (جماعت: {class_name})",
        "attendance_child": "آپ کے بچے {student_name} کی موجودہ حاضری {percentage}% ہے۔",
        "attendance_marked": "{student_name} کی {date} کے لیے '{status}' کے طور پر نشان دہی کی گئی۔",
        "school_analytics": "اسکول کی کل حاضری {overall}% ہے۔ کل طلباء: {total}۔",
        "support_created": "آپ کی درخواست ({request_id}) موصول ہو گئی ہے۔",
        "clarification_student": "آپ کس طالب علم کی حاضری چیک کرنا چاہتے ہیں؟",
        "denied": "سیکیورٹی وجوہات کی بناء پر یہ درخواست مسترد کر دی گئی ہے۔ {reason}"
    }
}

def generate_natural_response(
    intent: str, 
    tool_result: Optional[Dict[str, Any]], 
    persona: Dict[str, Any], 
    language: str = "English", 
    user_message: str = ""
) -> str:
    """
    Generates a natural, role-adapted, human-like response in the specified target language.
    Handles Gemini API and OpenAI API provider endpoints correctly when configured, 
    otherwise falls back to structured multi-lingual synthesis.
    """
    # 1. Gemini API Provider Integration
    if LLM_API_KEY and LLM_PROVIDER.lower() == "gemini":
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={LLM_API_KEY}"
            prompt = f"""
            You are XYZ AI, a human-like digital school assistant.
            Persona Title: {persona.get('title')}
            Tone Guidelines: {persona.get('tone_guidelines')}
            Target Language: {language}
            User Query: {user_message}
            Tool Execution Result: {json.dumps(tool_result or {})}
            Detected Intent: {intent}

            Rules:
            1. Respond naturally in {language}.
            2. Never invent fake attendance stats; strictly use the Tool Execution Result.
            3. If tool result is missing or denied, explain politely without exposing internal code.
            """
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            res = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=5)
            if res.status_code == 200:
                data = res.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                if text: return text.strip()
        except Exception:
            pass

    # 2. OpenAI API Provider Integration
    elif LLM_API_KEY and LLM_PROVIDER.lower() == "openai":
        try:
            url = "https://api.openai.com/v1/chat/completions"
            prompt = f"""
            You are XYZ AI, a human-like digital school assistant.
            Persona Title: {persona.get('title')}
            Tone Guidelines: {persona.get('tone_guidelines')}
            Target Language: {language}
            User Query: {user_message}
            Tool Execution Result: {json.dumps(tool_result or {})}
            Detected Intent: {intent}
            """
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "system", "content": prompt}],
                "temperature": 0.3
            }
            headers = {"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"}
            res = requests.post(url, json=payload, headers=headers, timeout=5)
            if res.status_code == 200:
                return res.json()["choices"][0]["message"]["content"].strip()
        except Exception:
            pass

    # 3. Local Structured Multi-lingual Synthesis Engine
    lang_templates = MULTILINGUAL_TEMPLATES.get(language, MULTILINGUAL_TEMPLATES["English"])

    # Error or Denied tool result
    if tool_result and not tool_result.get("success", True):
        error_msg = tool_result.get("error", "Action prohibited.")
        if "denied" in lang_templates:
            return lang_templates["denied"].format(reason=error_msg)
        return f"{persona.get('fallback_denied')} (Reason: {error_msg})"

    # Clarification intent
    if intent == "CLARIFICATION":
        if "clarification_student" in lang_templates:
            return lang_templates["clarification_student"]
        return "Whose attendance would you like me to check? Please specify the student's name."

    # GREETING
    if intent == "GREETING":
        if "greeting" in lang_templates:
            return lang_templates["greeting"]
        return f"{persona.get('greeting')}"

    # OWN ATTENDANCE
    elif intent == "GET_OWN_ATTENDANCE" and tool_result:
        pct = tool_result.get("overall_percentage", 90.0)
        cls = tool_result.get("class_name", "10-A")
        name = tool_result.get("student_name", "Student")
        if "attendance_student" in lang_templates:
            return lang_templates["attendance_student"].format(percentage=pct, class_name=cls)
        return f"Hello {name}! Your overall attendance currently stands at **{pct}%** in Class {cls}. You are maintaining great consistency! Would you like to review recent records?"

    # CHILD ATTENDANCE
    elif intent in ["GET_CHILD_ATTENDANCE", "GET_RECENT_ATTENDANCE", "FOLLOW_UP"] and tool_result:
        pct = tool_result.get("overall_percentage", 91.2)
        name = tool_result.get("student_name", "your child")
        recs = tool_result.get("recent_records") or tool_result.get("records") or []
        rec_summary = ""
        if recs:
            rec_summary = " Recent records: " + ", ".join([f"{r['date']}: {r['status'].capitalize()}" for r in recs[:3]]) + "."
        
        if "attendance_child" in lang_templates:
            return lang_templates["attendance_child"].format(student_name=name, percentage=pct) + rec_summary
        
        return f"I am happy to update you on {name}'s attendance. Currently, {name} has an overall attendance of **{pct}%**.{rec_summary} Would you like me to connect you with the class teacher for further discussions?"

    # MARK ATTENDANCE
    elif intent == "MARK_ATTENDANCE" and tool_result:
        msg = tool_result.get("message", "Attendance updated.")
        name = tool_result.get("student_name", "Student")
        date_str = tool_result.get("date", "today")
        status_val = tool_result.get("status", "absent")
        pct = tool_result.get("new_overall_attendance", 90.0)

        if "attendance_marked" in lang_templates:
            return lang_templates["attendance_marked"].format(student_name=name, date=date_str, status=status_val, percentage=pct)
        return f"Attendance updated: {msg} The revised overall attendance for {name} is now **{pct}%**."

    # SCHOOL ANALYTICS
    elif intent == "GET_SCHOOL_ATTENDANCE_ANALYTICS" and tool_result:
        overall = tool_result.get("overall_attendance_percentage", 92.5)
        total = tool_result.get("total_students", 5)
        class_wise = tool_result.get("class_wise", {})
        cls_str = ", ".join([f"{c}: {p}%" for c, p in class_wise.items()])

        if "school_analytics" in lang_templates:
            return lang_templates["school_analytics"].format(overall=overall, total=total) + f" ({cls_str})"
        return f"Good day, Principal. Overall school attendance is **{overall}%** across **{total} enrolled students**. Class breakdown: {cls_str}. Attendance trends remain positive."

    # SUPPORT REQUESTS
    elif intent in ["REQUEST_TEACHER_SUPPORT", "REQUEST_MANAGEMENT_SUPPORT"] and tool_result:
        req_id = tool_result.get("request_id", "REQ001")
        if "support_created" in lang_templates:
            return lang_templates["support_created"].format(request_id=req_id)
        return f"Your support call request (**{req_id}**) has been recorded successfully in the school system. A representative will review the request."

    elif intent in ["REQUEST_TEACHER_SUPPORT", "REQUEST_MANAGEMENT_SUPPORT"]:
        return "I can help you submit a support call request to school staff. Would you like me to record this request now?"

    # DEFAULT / UNKNOWN
    if language != "English" and "greeting" in lang_templates:
        return lang_templates["greeting"]

    return f"I'm here to assist with school attendance, teacher call requests, and academic inquiries. Could you please specify how I can help you today?"
