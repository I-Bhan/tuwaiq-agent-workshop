"""Evidence-led guided troubleshooting for 3D printers."""

from copy import deepcopy

FLOWS = {
    "stringing": [
        {"question": "Has the filament been exposed to humidity or shown popping/bubbles?", "component": "filament", "cause": "Moist filament", "check": "Inspect storage history and compare a small test with dry filament."},
        {"question": "Is the nozzle temperature above the filament maker's recommended range?", "component": "hotend", "cause": "Excessive nozzle temperature", "check": "Compare the slicer setting against the filament specification."},
        {"question": "Are retraction settings different from the filament profile?", "component": "extruder", "cause": "Retraction configuration", "check": "Review the slicer profile and run a small retraction test."},
    ],
    "bed adhesion": [
        {"question": "Is the build plate visibly dirty or oily?", "component": "bed", "cause": "Contaminated build plate", "check": "Clean the plate using the printer manufacturer's instructions."},
        {"question": "Does the first layer look uneven or too far from the plate?", "component": "bed", "cause": "First-layer calibration", "check": "Check leveling and first-layer calibration."},
    ],
    "under-extrusion": [
        {"question": "Are there gaps or broken lines in the printed part?", "component": "nozzle", "cause": "Partial nozzle blockage", "check": "With the printer off and cool, check for visible filament buildup. If you suspect a blockage, follow the manufacturer's nozzle maintenance guide."},
        {"question": "Does the extruder slip or click during printing?", "component": "extruder", "cause": "Filament feed problem", "check": "Inspect the filament path and extruder for resistance."},
    ],
    "warping": [
        {"question": "Are the corners lifting from the build plate?", "component": "bed", "cause": "Poor first-layer adhesion", "check": "Inspect plate cleanliness and first-layer contact."},
        {"question": "Is the print exposed to drafts or unstable chamber temperature?", "component": "chamber", "cause": "Cooling or drafts", "check": "Check enclosure and cooling guidance for the material."},
    ],
    "layer shifting": [
        {"question": "Did the print collide with an already lifted part?", "component": "motion", "cause": "Toolhead collision", "check": "Inspect the failed part and confirm the travel path was clear."},
        {"question": "Do belts or pulleys show visible looseness or slipping?", "component": "motion", "cause": "Motion system issue", "check": "Inspect belts and pulleys following the printer manual."},
    ],
}

SOURCE_URLS = {"stringing": "https://help.prusa3d.com/article/stringing-and-oozing_1805",
               "bed adhesion": "https://help.prusa3d.com/article/first-layer-issues_1804",
               "under-extrusion": "https://help.prusa3d.com/article/under-extrusion_2007",
               "warping": "https://help.prusa3d.com/article/warping_2011",
               "layer shifting": "https://help.prusa3d.com/article/layer-shifting_2020"}

GUIDE_CASES = {
    "stringing": ("Case 03", 3),
    "bed adhesion": ("Case 05", 5),
    "under-extrusion": ("Case 01", 1),
    "warping": ("Case 06", 6),
    "layer shifting": ("Case 02", 2),
}

# Plain-language context helps users answer based on what they actually observed.
HELP = {
    "stringing": [
        ("Look at the spool and recall whether it was left open in a humid place, or whether you heard popping during printing.", "تذكر هل تُركت البكرة مكشوفة في مكان رطب أو سمعت طقطقة أثناء الطباعة."),
        ("Find the nozzle temperature in your slicer and compare it with the range printed on the filament spool.", "ابحث عن حرارة الفوهة في برنامج التقطيع وقارنها بالنطاق المكتوب على بكرة الخامة."),
        ("In your slicer, check whether you changed the retraction settings from the filament profile. If you do not know, choose Unknown.", "في برنامج التقطيع، تحقق هل غيّرت إعدادات السحب عن ملف الخامة. إذا لم تعرف اختر لا أعلم."),
    ],
    "bed adhesion": [
        ("After the plate has cooled, look for fingerprints, dust, or residue on its surface.", "بعد أن يبرد السطح، ابحث عن بصمات أو غبار أو بقايا عليه."),
        ("Look at the first layer: gaps between lines or loose, round strands can be signs of poor contact.", "انظر للطبقة الأولى: الفراغات بين الخطوط أو الخيوط المستديرة غير الملتصقة قد تشير لضعف التلامس."),
    ],
    "under-extrusion": [
        ("On the failed print, look for gaps or very thin, broken lines. These can have several causes; they do not prove a clog.", "انظر للقطعة الفاشلة: هل ترى فراغات أو خطوطًا رفيعة ومتقطعة؟ قد تكون لها أسباب متعددة ولا تؤكد انسداد الفوهة."),
        ("Think back to the print: did you hear repeated clicking near the print head, or see the filament stop feeding?", "تذكر أثناء الطباعة: هل سمعت طقطقة متكررة قرب رأس الطباعة أو رأيت الخامة تتوقف عن الدخول؟"),
    ],
    "warping": [
        ("Look at the bottom of the failed part and check whether its corners curled away from the plate.", "انظر لأسفل القطعة الفاشلة: هل انحنت الزوايا وارتفعت عن سطح الطباعة؟"),
        ("Check whether a fan, air conditioner, or open door was blowing toward the printer.", "تحقق هل كانت مروحة أو مكيف أو نافذة توجه الهواء نحو الطابعة."),
    ],
    "layer shifting": [
        ("Look for a raised edge or mark where the nozzle may have hit the print. Choose Unknown if you did not see it happen.", "ابحث عن حافة مرتفعة أو أثر اصطدام، واختر لا أعلم إذا لم تشاهد ما حدث."),
        ("Turn the printer off and let it cool, then look at the belts without pulling or adjusting them.", "أطفئ الطابعة واتركها تبرد، ثم انظر إلى السيور دون شدها أو تعديلها."),
    ],
}

AR = {
    "stringing": "تنسيل الخامة", "bed adhesion": "ضعف التصاق السطح", "under-extrusion": "نقص البثق",
    "warping": "التواء القطعة", "layer shifting": "انزياح الطبقات",
    "Has the filament been exposed to humidity or shown popping/bubbles?": "هل تعرضت الخامة للرطوبة أو سمعت طقطقة ولاحظت فقاعات؟",
    "Is the nozzle temperature above the filament maker's recommended range?": "هل حرارة الفوهة أعلى من النطاق الذي توصي به الشركة المصنّعة للخامة؟",
    "Are retraction settings unverified or outside the filament profile?": "هل إعدادات السحب غير متحقق منها أو خارج ملف الخامة؟",
    "Are retraction settings different from the filament profile?": "هل تختلف إعدادات السحب عن ملف الخامة؟",
    "Is the build plate visibly dirty or oily?": "هل يظهر على سطح الطباعة اتساخ أو زيوت؟",
    "Does the first layer look uneven or too far from the plate?": "هل تبدو الطبقة الأولى غير متساوية أو بعيدة عن السطح؟",
    "Are there gaps or broken lines in the printed part?": "هل تظهر فراغات أو خطوط متقطعة في القطعة؟",
    "With the printer off and cool, check for visible filament buildup. If you suspect a blockage, follow the manufacturer's nozzle maintenance guide.": "أطفئ الطابعة واتركها تبرد، ثم ابحث عن تراكم ظاهر للخامة. إذا اشتبهت في انسداد، اتبع دليل صيانة الفوهة من الشركة المصنّعة.",
    "Does the extruder slip or click during printing?": "هل ينزلق الطارد أو يصدر طقطقة أثناء الطباعة؟",
    "Are the corners lifting from the build plate?": "هل ترتفع زوايا القطعة عن سطح الطباعة؟",
    "Is the print exposed to drafts or unstable chamber temperature?": "هل تتعرض الطباعة لتيار هواء أو حرارة حجرة غير مستقرة؟",
    "Did the print collide with an already lifted part?": "هل اصطدم رأس الطباعة بجزء مرتفع من القطعة؟",
    "Do belts or pulleys show visible looseness or slipping?": "هل يظهر ارتخاء أو انزلاق في السيور أو البكرات؟",
    "Moist filament": "خامة رطبة", "Excessive nozzle temperature": "حرارة فوهة مرتفعة", "Retraction configuration": "إعدادات السحب",
    "Contaminated build plate": "سطح طباعة متسخ", "First-layer calibration": "معايرة الطبقة الأولى", "Partial nozzle blockage": "انسداد جزئي في الفوهة",
    "Filament feed problem": "مشكلة تغذية الخامة", "Poor first-layer adhesion": "ضعف التصاق الطبقة الأولى", "Cooling or drafts": "التبريد أو تيارات الهواء",
    "Toolhead collision": "اصطدام رأس الطباعة", "Motion system issue": "مشكلة في نظام الحركة",
    "Inspect storage history and compare a small test with dry filament.": "راجع طريقة تخزين الخامة وقارن بطباعة اختبار صغيرة بخامة جافة.",
    "Compare the slicer setting against the filament specification.": "قارن إعداد الحرارة في برنامج التقطيع بمواصفات الخامة.",
    "Review the slicer profile and run a small retraction test.": "راجع ملف التقطيع وأجرِ اختبار سحب صغيرًا.",
    "Clean the plate using the printer manufacturer's instructions.": "نظّف السطح وفق تعليمات الشركة المصنّعة للطابعة.",
    "Check leveling and first-layer calibration.": "تحقق من التسوية ومعايرة الطبقة الأولى.",
    "Inspect the nozzle using the manufacturer's maintenance procedure.": "افحص الفوهة وفق إجراء الصيانة الذي تحدده الشركة المصنّعة.",
    "Inspect the filament path and extruder for resistance.": "افحص مسار الخامة والطارد بحثًا عن مقاومة أو انسداد.",
    "Inspect plate cleanliness and first-layer contact.": "افحص نظافة السطح وتلامس الطبقة الأولى معه.",
    "Check enclosure and cooling guidance for the material.": "راجع إرشادات الحجرة والتبريد المناسبة للخامة.",
    "Inspect the failed part and confirm the travel path was clear.": "افحص القطعة الفاشلة وتأكد من خلو مسار الحركة من العوائق.",
    "Inspect belts and pulleys following the printer manual.": "افحص السيور والبكرات وفق دليل الطابعة.",
}

def localize(value, language):
    return AR.get(value, value) if language == "ar" else value


def evaluate(payload):
    if not isinstance(payload, dict):
        raise ValueError("Expected an object.")
    printer = str(payload.get("printer", "")).strip()[:100]
    material = str(payload.get("material", "")).strip()[:50]
    issue = str(payload.get("issue", "")).strip().lower()
    answers = payload.get("answers", [])
    language = payload.get("language", "en")
    if language not in ("ar", "en"):
        raise ValueError("Invalid language.")
    if not printer or not material or issue not in FLOWS or not isinstance(answers, list):
        raise ValueError("Choose a printer, material, and supported issue.")
    questions = FLOWS[issue]
    if len(answers) > len(questions) or any(answer not in ("yes", "no", "unknown") for answer in answers):
        raise ValueError("Invalid inspection answers.")
    candidates = []
    for index, item in enumerate(questions):
        answer = answers[index] if index < len(answers) else None
        status = "supported" if answer == "yes" else "less likely" if answer == "no" else "unverified"
        if issue == "under-extrusion" and index == 0:
            status = "unverified"
        reason = ("User-reported symptom matches this possibility." if answer == "yes" else
                  "User did not observe this symptom; the cause remains possible." if answer == "no" else
                  "No inspection result is available.")
        candidates.append({"component": item["component"], "cause": localize(item["cause"], language), "question": localize(item["question"], language),
                           "answer": answer, "status": status, "check": localize(item["check"], language),
                           "reason": ({"yes": "الملاحظة التي ذكرها المستخدم تدعم هذا الاحتمال.", "no": "لم يلاحظ المستخدم هذه العلامة؛ وما زال السبب ممكنًا.",
                                       "unknown": "لا تتوفر نتيجة فحص بعد."}.get(answer, "لا تتوفر نتيجة فحص بعد.") if language == "ar" else reason)})
    next_question = localize(questions[len(answers)]["question"], language) if len(answers) < len(questions) else None
    next_help = (HELP[issue][len(answers)][1 if language == "ar" else 0]
                 if len(answers) < len(questions) else None)
    case, page = GUIDE_CASES[issue]
    guide_source = {
        "title": f"دليل الأعطال المرئي، {case}، صفحة {page}" if language == "ar" else f"Visual fault guide, {case}, page {page}",
        "scope": "مرجع نصي؛ صور الدليل ومصادرها وتراخيصها غير متحققة." if language == "ar" else "Text reference only; guide images and their sources and licenses are unverified.",
    }
    return {"printer": printer, "material": material, "issue": issue,
            "next_question": next_question, "next_help": next_help, "question_number": len(answers) + 1 if next_question else None,
            "total_questions": len(questions), "candidates": candidates,
            "evidence": [{"observation": localize(item["question"], language), "response": answers[index], "origin": "إفادة المستخدم" if language == "ar" else "user-reported"}
                         for index, item in enumerate(questions[:len(answers)])],
            "sources": [{"title": "إرشادات Prusa لاستكشاف الأعطال" if language == "ar" else "Prusa troubleshooting guidance", "url": SOURCE_URLS[issue],
                         "scope": "إرشادات عامة، وليست تشخيصًا مؤكدًا لطابعة K1C" if language == "ar" else "General FDM guidance, not a confirmed K1C repair procedure"}, guide_source],
            "limitations": "الإجابات إفادات من المستخدم، ولا يوجد قياس مادي أو عطل مؤكد." if language == "ar" else "These answers are user reports. No physical measurement or confirmed fault is available.",
            "complete": next_question is None}
