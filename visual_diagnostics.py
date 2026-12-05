"""Conservative visual inspection using an existing multimodal model."""
import base64
import json
import math
import re

import config
import llm
from diagnostic_session import SOURCE_URLS

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}
GUIDE_CASES = {
    "under-extrusion": ("Case 01", 1),
    "layer shifting": ("Case 02", 2),
    "stringing": ("Case 03", 3),
    "bed adhesion": ("Case 05", 5),
    "warping": ("Case 06", 6),
}
HOTEND_BLOB_CHECKS = {
    "ar": [
        "أوقف الطباعة واترك الرأس يبرد تمامًا قبل أي فحص بصري.",
        "لا تلمس البلاستيك أو الأسلاك، ولا تستخدم مسدس حرارة أو مجففًا؛ اتبع دليل الشركة المصنّعة أو اطلب صيانة مؤهلة.",
        "بعد فصل الطاقة وبرودة الطابعة، لاحظ بصريًا هل يقتصر التجمع على الخارج، دون سحب البلاستيك أو تفكيك الرأس.",
    ],
    "en": [
        "Stop printing and let the print head cool completely before a visual check.",
        "Do not touch the plastic or wires, and do not use a heat gun or dryer; follow the manufacturer's guide or contact qualified service.",
        "With power disconnected and the printer cool, observe whether the buildup is only on the outside; do not pull plastic or disassemble the head.",
    ],
}
SAFE_CHECKS = {
    "ar": {
        "stringing": ["قارن حرارة الفوهة بالنطاق المكتوب على الخامة.", "تحقق من تخزين الخامة وجفافها وفق تعليمات الشركة.", "راجع إعدادات السحب في برنامج التقطيع."],
        "bed adhesion": ["بعد أن يبرد السطح، نظّفه وفق تعليمات الشركة المصنّعة.", "افحص شكل الطبقة الأولى من دون لمس أجزاء ساخنة."],
        "under-extrusion": ["أطفئ الطابعة واتركها تبرد، ثم افحص مسار الخامة بصريًا.", "إذا اشتبهت في انسداد، اتبع إجراء الصيانة في دليل الشركة المصنّعة."],
        "warping": ["افحص هل ترتفع زوايا القطعة عن السطح بعد أن تبرد.", "قارن إعدادات السطح بتوصيات الشركة المصنّعة للخامة."],
        "layer shifting": ["أطفئ الطابعة واتركها تبرد، ثم افحص السيور والعوائق بصريًا من دون شدها.", "راجع سجل الطباعة وإعدادات السرعة بحثًا عن اصطدام محتمل."],
    },
    "en": {
        "stringing": ["Compare nozzle temperature with the range on the filament label.", "Check filament storage and drying guidance from its maker.", "Review retraction settings in the slicer."],
        "bed adhesion": ["After the plate cools, clean it according to the printer maker's instructions.", "Inspect the first layer without touching hot parts."],
        "under-extrusion": ["Turn the printer off and let it cool, then visually inspect the filament path.", "If you suspect a clog, follow the printer maker's maintenance procedure."],
        "warping": ["After the part cools, check whether its corners lifted from the plate.", "Compare bed settings with the filament maker's recommendations."],
        "layer shifting": ["Turn the printer off and let it cool, then visually inspect belts and obstructions without pulling them.", "Review print history and speed settings for a possible collision."],
    },
}
HOTEND_BLOB = re.compile(
    r"hot\s*end|hotend|blob|nozzle.{0,30}(?:plastic|buildup|leak)|"
    r"(?:plastic|buildup|leak).{0,30}nozzle|تجمع.{0,30}بلاستيك|الرأس الساخن|حول الفوهة|"
    r"(?:كتل|تجمع|تراكم).{0,40}(?:خيوط|بلاستيك|فتيل).{0,40}(?:فوهة|رأس)|"
    r"(?:فوهة|رأس الطباعة).{0,35}(?:كتل|تجمع|تراكم|ملتصق)",
    re.IGNORECASE,
)
VISIBLE_BLOB = re.compile(
    r"(?:blob|buildup|build-up|accumulat|leak).{0,45}(?:nozzle|hotend|toolhead|print head)|"
    r"(?:nozzle|hotend|toolhead|print head).{0,45}(?:blob|buildup|build-up|accumulat|leak)|"
    r"(?:كتل|تجمع|تراكم).{0,70}(?:فوهة|رأس)|"
    r"(?:بلاستيك|خيوط).{0,40}(?:متجمع|ملتصق).{0,30}(?:فوهة|رأس)",
    re.IGNORECASE,
)
SYSTEM = """Inspect a 3D printer or failed print image. Return ONLY a JSON object with:
visible_evidence: array of short strings describing observable features;
suspected_issues: array of {issue, reason, confidence} where confidence is low/medium only;
regions: array of {label, x, y, width, height} normalized 0..1 image coordinates, ONLY if a visible feature can be localized;
recommended_checks: array of safe, non-invasive checks;
uncertainties: array of things image cannot establish;
component: short name or null; issue_category: one of stringing, bed adhesion, under-extrusion, warping, layer shifting, or null.
image_relevant: true only if the image clearly depicts a real 3D printer or a real 3D printed object; false for drawings, diagrams, unrelated or uncertain images. If false, leave suspected_issues, regions and recommended_checks empty and issue_category null. Do not describe invented textures or layers.
Describe observations without naming a cause. A rough surface or gaps alone do not prove under-extrusion or a clogged nozzle. Separate stringing (fine strands spanning an otherwise intact print) from spaghetti failure (loose tangled filament from a collapsed print). Layer shifting needs a displaced section relative to the lower layers. A blob around the hotend is outside the supported categories, so issue_category must be null. Never infer hidden electrical failures or assert a confirmed fault. If image is unclear or unrelated, say so and leave suspected_issues/regions empty. A region must enclose the ENTIRE contiguous visible feature named by its label, with only a small margin. Do not box just one fragment or include much of the surrounding component/background. If the feature's full extent is unclear, leave the box empty. Do not suggest touching hot or energized components. No markdown."""


def expand_region(x, y, width, height, factor=1.5, max_area=0.3):
    """Add a modest margin around model boxes to reduce clipped feature edges."""
    scale = min(factor, math.sqrt(max_area / (width * height)))
    expanded_width, expanded_height = width * scale, height * scale
    center_x, center_y = x + width / 2, y + height / 2
    left = max(0.0, center_x - expanded_width / 2)
    top = max(0.0, center_y - expanded_height / 2)
    right = min(1.0, center_x + expanded_width / 2)
    bottom = min(1.0, center_y + expanded_height / 2)
    return left, top, right - left, bottom - top


def analyze(payload):
    if not isinstance(payload, dict):
        raise ValueError("Expected an object.")
    mime = payload.get("mime")
    if mime not in MIME_TYPES:
        raise ValueError("Upload a JPEG, PNG, or WebP image.")
    encoded = payload.get("image")
    if not isinstance(encoded, str) or len(encoded) > MAX_IMAGE_BYTES * 1.4 + 100:
        raise ValueError("Image must be under 5 MB.")
    try:
        raw = base64.b64decode(encoded, validate=True)
    except Exception as error:
        raise ValueError("Invalid image data.") from error
    if not raw or len(raw) > MAX_IMAGE_BYTES:
        raise ValueError("Image must be under 5 MB.")
    if mime == "image/png" and not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Image format does not match PNG.")
    if mime == "image/jpeg" and not raw.startswith(b"\xff\xd8"):
        raise ValueError("Image format does not match JPEG.")
    if mime == "image/webp" and raw[:4] != b"RIFF":
        raise ValueError("Image format does not match WebP.")
    provider = config.PROVIDERS[config.LLM_PROVIDER]
    language = payload.get("language", "en")
    if language not in ("ar", "en"):
        raise ValueError("Invalid language.")
    prompt = SYSTEM + ("\nWrite ALL user-facing text in clear, simple Arabic, including region labels, issue names, reasons, checks, and uncertainties. Only JSON keys, confidence and issue_category values remain English." if language == "ar" else "\nWrite all user-facing text in clear, simple English.") + "\nFor a beginner: at most 3 short visible observations, 2 possible issues, 3 practical safe checks, and 2 uncertainties. Each item should be one short sentence. Say 'may indicate', never claim the image proves a cause."
    response = llm.get_client().chat.completions.create(
        model=provider["model"], timeout=config.LLM_TIMEOUT_SECONDS,
        max_tokens=1100, response_format={"type": "json_object"},
        messages=[{"role": "system", "content": prompt},
                  {"role": "user", "content": [{"type": "text", "text": "Printer: " + str(payload.get("printer", "unknown"))[:100] + ". Inspect visible evidence only."},
                                                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{encoded}", "detail": "high"}}]}],
    )
    try:
        result = json.loads(response.choices[0].message.content or "{}")
    except (ValueError, AttributeError) as error:
        raise RuntimeError("The image model did not return a valid result. Try again.") from error
    if not isinstance(result, dict) or not isinstance(result.get("image_relevant"), bool) or any(
        not isinstance(result.get(key), list)
        for key in ("visible_evidence", "suspected_issues", "regions", "recommended_checks", "uncertainties")
    ):
        raise RuntimeError("The image model returned an incomplete result. Try again.")
    if not result["image_relevant"]:
        result.update(visible_evidence=[], suspected_issues=[], regions=[], recommended_checks=[], issue_category=None)
    for key, limit in (("visible_evidence", 3), ("recommended_checks", 3), ("uncertainties", 2)):
        result[key] = [item[:500] for item in result[key][:limit] if isinstance(item, str)]
    result["issue_category"] = result.get("issue_category") if result.get("issue_category") in SAFE_CHECKS["en"] else None
    observed_context = " ".join(result["visible_evidence"] + [str(result.get("component", ""))])
    hotend_blob = bool(HOTEND_BLOB.search(observed_context))
    # A bounded backend signal for component mapping; never use the model's free-text component as an ID.
    result["visual_signal"] = ("hotend_blob" if result["image_relevant"] and
                               VISIBLE_BLOB.search(" ".join(result["visible_evidence"])) else None)
    if hotend_blob:
        # This is a safety-critical case. Do not trust free-form model repair instructions.
        result["recommended_checks"] = HOTEND_BLOB_CHECKS[language]
    else:
        category = result["issue_category"]
        result["recommended_checks"] = SAFE_CHECKS[language].get(category, [])
        if not result["recommended_checks"] and result["image_relevant"]:
            result["recommended_checks"] = (["لا تلمس المكونات الساخنة أو الكهربائية؛ اتبع تعليمات الشركة المصنّعة."] if language == "ar"
                                             else ["Do not touch hot or powered components; follow the manufacturer's instructions."])
    clean_regions = []
    for region in result["regions"][:5]:
        if not isinstance(region, dict):
            continue
        try:
            x, y, w, h = (float(region[k]) for k in ("x", "y", "width", "height"))
        except (KeyError, TypeError, ValueError):
            continue
        if 0 <= x <= 1 and 0 <= y <= 1 and 0 < w <= 1 - x and 0 < h <= 1 - y and w * h <= 0.3:
            x, y, w, h = expand_region(x, y, w, h)
            clean_regions.append({"label": str(region.get("label", "Visible feature"))[:100], "x": x, "y": y, "width": w, "height": h})
    result["regions"] = clean_regions if result["visible_evidence"] else []
    result["suspected_issues"] = [{"issue": str(item.get("issue", ""))[:150], "reason": str(item.get("reason", ""))[:500], "confidence": item["confidence"]}
                                  for item in result["suspected_issues"][:2] if isinstance(item, dict) and item.get("confidence") in ("low", "medium")]
    result["issue_category"] = result.get("issue_category") if result.get("issue_category") in ("stringing", "bed adhesion", "under-extrusion", "warping", "layer shifting") else None
    result["language"] = language
    result["disclaimer"] = ("النتيجة احتمال، والصورة وحدها لا تؤكد العطل." if language == "ar" else "A possible cause, not a confirmed fault.")
    result["sources"] = []
    category = result["issue_category"]
    if category:
        result["sources"].append({
            "title": "إرشادات Prusa العامة" if language == "ar" else "General Prusa troubleshooting",
            "url": SOURCE_URLS[category],
            "scope": "إرشادات عامة لا تؤكد العطل في الصورة." if language == "ar" else "General guidance; it does not verify the fault in this image.",
        })
        case, page = GUIDE_CASES[category]
        result["sources"].append({
            "title": f"دليل الأعطال المرئي، {case}، صفحة {page}" if language == "ar" else f"Visual fault guide, {case}, page {page}",
            "scope": "مرجع نصي؛ صور الدليل غير مرفقة ومصادرها وتراخيصها غير متحققة." if language == "ar" else "Text reference only; guide images are omitted and their sources and licenses are unverified.",
        })
    elif hotend_blob:
        result["sources"].append({
            "title": "دليل الأعطال المرئي، Case 04، صفحة 4" if language == "ar" else "Visual fault guide, Case 04, page 4",
            "scope": "مرجع نصي؛ صور الدليل ومصادرها وتراخيصها غير متحققة." if language == "ar" else "Text reference only; guide images and their sources and licenses are unverified.",
        })
    return result
