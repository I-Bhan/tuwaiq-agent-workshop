"""Deterministic K1C component map. No live printer state is available."""

import diagnostic_session

MANUAL_URL = "https://cdn.creality.com/ow/official/8d7f37c1-06b3-481a-a051-c0369ffdacb8.pdf"
PARTS_URL = "https://vip.creality.com/en/exploded-view-detail/159"
SUPPORT_URL = "https://www.creality.com/support/k1c-carbon-3d-printer"
BELTS_URL = "https://wiki.creality.com/en/k1-flagship-series/k1-series-general-documents/xy-axis-belt-tension"

# The catalog is deliberately small and reviewed. LLM prose is never a component ID.
CATALOG = {
    "nozzle": ("الفوهة", "Nozzle", "تخرج منها الخامة المنصهرة.", "Extrudes molten filament.", "نقص البثق، تراكم الخامة", "Under-extrusion, filament buildup", "فراغات في الطبقات أو خامة متجمعة حول الرأس.", "Gaps in layers or material collecting around the toolhead.", "بعد إيقاف الطابعة وبرودتها، افحص التراكم الظاهر فقط. اتبع دليل Creality قبل فك الفوهة.", "With the printer off and cool, check only visible buildup. Follow Creality's guide before removing the nozzle."),
    "hotend": ("الرأس الساخن", "Hotend", "يسخن الخامة قبل خروجها من الفوهة.", "Heats filament before it reaches the nozzle.", "تدفق غير منتظم، تراكم الخامة", "Uneven flow, filament buildup", "تجمع خامة قرب الرأس أو طباعة غير منتظمة.", "Material near the toolhead or an uneven print.", "قارن إعداد الحرارة بمواصفات الخامة. لا تلمس الرأس وهو ساخن أو موصول بالكهرباء.", "Compare the temperature setting with the filament specification. Do not touch a hot or powered toolhead."),
    "extruder": ("الطارد", "Extruder", "يدفع الخامة نحو الرأس الساخن.", "Feeds filament into the hotend.", "تعثر تغذية الخامة", "Filament feed trouble", "نقر متكرر أو تدفق متقطع أثناء الطباعة.", "Clicking or intermittent flow while printing.", "أوقف الطابعة واتركها تبرد، ثم افحص مسار الخامة الظاهر. اتبع دليل Creality قبل الفك.", "Turn the printer off and let it cool, then inspect the visible filament path. Follow Creality's guide before disassembly."),
    "thermistor": ("حساس الحرارة", "Thermistor", "يقيس حرارة الرأس الساخن.", "Measures hotend temperature.", "قراءة حرارة غير طبيعية", "Abnormal temperature reading", "قراءة حرارة غير متوقعة على الشاشة؛ لا يمكن تأكيد سببها من الصورة.", "Unexpected temperature reading on screen; a photo cannot confirm its cause.", "اقرأ رسالة الخطأ ودليل الشركة. لا تفحص الأسلاك أو الدوائر بنفسك.", "Check the error message and manufacturer guide. Do not inspect wiring or circuits yourself."),
    "heating_element": ("عنصر التسخين", "Heating Element", "يسخن الرأس الساخن.", "Supplies heat to the hotend.", "مشكلة تسخين محتملة", "Possible heating issue", "عدم بلوغ الحرارة المطلوبة، وله أسباب متعددة.", "Target temperature is not reached; there are several possible causes.", "تحقق من رسالة الخطأ فقط، ثم اتبع دعم Creality؛ لا تلمس العنصر أو أسلاكه.", "Check the displayed error only, then follow Creality support; do not touch the element or wires."),
    "build_plate": ("سطح الطباعة", "Build Plate", "يحمل القطعة أثناء الطباعة.", "Supports the print while it is made.", "ضعف الالتصاق، التواء القطعة", "Poor adhesion, warping", "انفصال الطبقة الأولى أو ارتفاع الزوايا.", "First-layer separation or lifted corners.", "بعد أن يبرد السطح، تحقق بصريًا من نظافته والطبقة الأولى. اتبع تعليمات تنظيف السطح من الشركة.", "After the plate cools, visually check cleanliness and the first layer. Follow the maker's plate-cleaning instructions."),
    "cooling_fan": ("مروحة التبريد", "Cooling Fan", "تساعد على تبريد الطبعة أو أجزاء الرأس.", "Helps cool the print or toolhead parts.", "تبريد غير ملائم", "Unsuitable cooling", "تشوه التفاصيل أو اختلاف التبريد؛ لا تحدد الصورة المروحة المعطلة.", "Deformed details or uneven cooling; a photo cannot identify a failed fan.", "راجع إعدادات التبريد في ملف الخامة، ولا تلمس المروحة أثناء التشغيل.", "Review cooling settings in the material profile; do not touch a running fan."),
    "belts": ("الأحزمة", "Belts", "تنقل حركة رأس الطباعة.", "Move the toolhead along its path.", "انزياح الطبقات", "Layer shifting", "انتقال واضح في موضع الطبقات.", "A visible displacement between layers.", "والطابعة متوقفة، افحص وجود عائق ظاهر. اتبع دليل الشركة قبل ضبط الأحزمة.", "With the printer off, look for a visible obstruction. Follow the manufacturer guide before adjusting belts."),
    "filament_sensor": ("حساس الخامة", "Filament Sensor", "يرصد وجود الخامة في مسار التغذية.", "Detects filament in the feed path.", "تنبيه خامة غير متوقع", "Unexpected filament alert", "تنبيه بغياب الخامة رغم وجودها، وله أسباب أخرى محتملة.", "A missing-filament alert despite loaded filament; other causes are possible.", "اقرأ التنبيه وتحقق من مسار الخامة الظاهر، ثم راجع دليل K1C.", "Read the alert and inspect the visible filament path, then consult the K1C guide."),
    "mainboard": ("اللوحة الرئيسية", "Mainboard", "تنسق أوامر الطابعة ومكوناتها الإلكترونية.", "Coordinates printer controls and electronics.", "أخطاء تشغيل متعددة الأسباب", "Operation errors with many possible causes", "رسالة خطأ أو تعطل تشغيل؛ الصورة لا تكشف حالة اللوحة.", "Error messages or failed operation; a photo cannot assess the board.", "دوّن رمز الخطأ وراجع دعم Creality. لا تفتح حجرة الإلكترونيات للمحاولة الذاتية.", "Record the error code and consult Creality support. Do not open the electronics compartment yourself."),
}

ISSUE_COMPONENTS = {
    "stringing": ("hotend", "extruder"),
    "bed adhesion": ("build_plate",),
    "under-extrusion": ("nozzle", "extruder", "hotend"),
    "warping": ("build_plate", "cooling_fan"),
    "layer shifting": ("belts",),
}
SIGNAL_COMPONENTS = {"hotend_blob": ("hotend", "nozzle")}

FLOW_COMPONENTS = {"bed": "build_plate", "nozzle": "nozzle", "extruder": "extruder", "hotend": "hotend"}
SOURCE_BY_COMPONENT = {
    "nozzle": (("manual", MANUAL_URL), ("parts", PARTS_URL)),
    "hotend": (("parts", PARTS_URL), ("support", SUPPORT_URL)),
    "extruder": (("parts", PARTS_URL), ("support", SUPPORT_URL)),
    "thermistor": (("support", SUPPORT_URL),),
    "heating_element": (("parts", PARTS_URL), ("support", SUPPORT_URL)),
    "build_plate": (("manual", MANUAL_URL), ("support", SUPPORT_URL)),
    "cooling_fan": (("manual", MANUAL_URL), ("parts", PARTS_URL)),
    "belts": (("belts", BELTS_URL), ("support", SUPPORT_URL)),
    "filament_sensor": (("manual", MANUAL_URL), ("support", SUPPORT_URL)),
    "mainboard": (("support", SUPPORT_URL),),
}


def component_sources(component_id, language):
    names = {
        "manual": ("دليل K1C الرسمي", "Official K1C manual"),
        "parts": ("مخطط قطع K1C", "K1C parts view"),
        "belts": ("دليل أحزمة سلسلة K1", "K1-series belt guide"),
        "support": ("دعم Creality لطابعة K1C", "Creality K1C support"),
    }
    scopes = {
        "manual": ("يوضح المكونات الظاهرة؛ لا يؤكد عطلًا.", "Shows visible parts; does not confirm a fault."),
        "parts": ("يوضح أسماء القطع وتجميعها؛ لا يؤكد عطلًا.", "Shows part names and assembly; does not confirm a fault."),
        "belts": ("مرجع لسلسلة K1؛ تحقق من إصدار طابعتك قبل أي ضبط.", "K1-series guidance; verify your revision before adjustments."),
        "support": ("للبحث عن تعليمات تخص إصدارك؛ لا توجد هنا خطوات صيانة مفصلة للمكون.", "Check your revision's guidance; no detailed service steps are supplied here."),
    }
    index = 0 if language == "ar" else 1
    return [{"title": names[kind][index], "url": url, "scope": scopes[kind][index]}
            for kind, url in SOURCE_BY_COMPONENT[component_id]]


def validate_component_id(value):
    if not isinstance(value, str) or value not in CATALOG:
        raise ValueError("Unknown component ID.")
    return value


def build_map(payload):
    if not isinstance(payload, dict):
        raise ValueError("Expected an object.")
    language = payload.get("language", "en")
    if language not in ("ar", "en"):
        raise ValueError("Invalid language.")
    checked = payload.get("checked_ids", [])
    if not isinstance(checked, list) or len(checked) > len(CATALOG):
        raise ValueError("Invalid checked components.")
    checked = {validate_component_id(value) for value in checked}
    issue = payload.get("issue")
    visual_issue = payload.get("visual_issue")
    visual_signal = payload.get("visual_signal")
    if issue is not None and issue not in ISSUE_COMPONENTS:
        raise ValueError("Unknown issue category.")
    if visual_issue is not None and visual_issue not in ISSUE_COMPONENTS:
        raise ValueError("Unknown visual issue category.")
    if visual_signal is not None and visual_signal not in SIGNAL_COMPONENTS:
        raise ValueError("Unknown visual signal.")
    answers = payload.get("answers", [])
    if not isinstance(answers, list):
        raise ValueError("Invalid answers.")
    status = {component_id: "not_assessed" for component_id in CATALOG}
    origin = {component_id: "none" for component_id in CATALOG}
    for category, category_origin in ((visual_issue, "visual_category"), (issue, "issue_category")):
        if category:
            for component_id in ISSUE_COMPONENTS[category]:
                status[component_id] = "needs_inspection"
                origin[component_id] = category_origin
    if visual_signal:
        for component_id in SIGNAL_COMPONENTS[visual_signal]:
            status[component_id] = "needs_inspection"
            origin[component_id] = "visual_signal"
    if issue:
        result = diagnostic_session.evaluate({"printer": "Creality K1C", "material": "PLA", "issue": issue,
                                              "answers": answers, "language": language})
        for index, candidate in enumerate(result["candidates"]):
            component_id = ("belts" if issue == "layer shifting" and index == 1
                            else FLOW_COMPONENTS.get(candidate["component"]))
            if component_id and candidate["status"] == "supported":
                status[component_id] = "suspected"
                origin[component_id] = "user_reported_symptom"
    elif answers:
        raise ValueError("Answers require an issue category.")
    for component_id in checked:
        status[component_id] = "user_checked"
        origin[component_id] = "user_reported_check"
    components = []
    for component_id, fields in CATALOG.items():
        ar = language == "ar"
        components.append({
            "id": component_id, "name": fields[0 if ar else 1], "english_name": fields[1],
            "function": fields[2 if ar else 3], "possible_issues": fields[4 if ar else 5],
            "possible_symptoms": fields[6 if ar else 7], "safe_check": fields[8 if ar else 9],
            "status": status[component_id], "origin": origin[component_id],
            "sources": component_sources(component_id, language),
        })
    return {"model": "Creality K1C", "schematic": True, "live_telemetry": False,
            "components": components,
            "disclaimer": "خريطة توضيحية؛ الحالات احتمالات مبنية على الصورة وإفادتك، ولا يوجد اتصال مباشر بالطابعة." if language == "ar" else
                          "Illustrative map; states are possibilities from the image and your reports. No live printer connection."}


def source_excerpt(component_id, language="en"):
    """Retrieve background from the RAG index, with local keyword fallback while it warms up."""
    validate_component_id(component_id)
    if language not in ("ar", "en"):
        raise ValueError("Invalid language.")
    import rag
    import config
    query = f"Creality K1C {CATALOG[component_id][1]} component function troubleshooting"
    allowed = {"8d7f37c1-06b3-481a-a051-c0369ffdacb8.pdf", "k1c_component_reference.md"}
    store = getattr(rag, "_index", None)
    if store is None:
        path = config.CORPUS_DIR / "k1c_component_reference.md"
        text = rag.read_file(path) if path.is_file() else ""
        chunks = rag.make_chunks([{"source": path.name, "text": text}]) if text else []
        hits = rag.keyword_search(query, chunks, k=8)
        heading = f"> {CATALOG[component_id][1].lower()}:"
        hits = [hit for hit in hits if heading in hit.get("text", "").lower()]
        retrieval = "keyword_fallback"
    else:
        hits = rag.search(store, query, k=8)
        retrieval = "semantic_rag"
    excerpts = [{"source": hit["source"], "id": hit["id"], "text": hit["text"][:450],
                 "url": MANUAL_URL if hit["source"].endswith(".pdf") else None,
                 "scope": "K1C reference; verify the manual for maintenance."}
                for hit in hits if hit.get("source") in allowed and CATALOG[component_id][1].lower() in hit.get("text", "").lower()]
    return {"component_id": component_id, "retrieval": retrieval, "excerpts": excerpts[:2]}
