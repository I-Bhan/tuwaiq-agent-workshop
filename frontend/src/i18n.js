export const translations = {
  "YOUR 3D PRINTING ASSISTANT":"مساعدك للطباعة ثلاثية الأبعاد", "History":"السجل", "New chat":"محادثة جديدة", "Chat history":"سجل المحادثات",
  "Conversation history":"سجل المحادثات", "Close history":"إغلاق السجل", "Your conversations will appear here.":"ستظهر محادثاتك هنا.", "Saved on this browser and device.":"محفوظة على هذا المتصفح والجهاز.",
  "Printer diagnosis workspace":"مساحة تشخيص الطابعة", "MAKER AGENT / INSPECTION DESK":"مايكر إيجنت / منصة الفحص", "Investigate your K1C":"افحص طابعة K1C", "Upload a photo, inspect the visible evidence, then walk through targeted checks.":"ارفع صورة، راجع ما يظهر فيها، ثم اتبع خطوات الفحص.", "Evidence-led diagnosis":"تشخيص يستند إلى الأدلة",
  "Visual inspection":"فحص الصورة", "Analyzing image…":"جارٍ تحليل الصورة…", "Choose a printer or failed-print photo":"اختر صورة للطابعة أو للطباعة الفاشلة", "JPEG, PNG or WebP · maximum 5 MB":"JPEG أو PNG أو WebP · الحد 5 ميجابايت", "Uploaded printer inspection":"صورة الطابعة المرفوعة",
  "The photo is not saved with this report; its written findings are retained.":"لا تُحفظ الصورة مع التقرير؛ تبقى الملاحظات النصية محفوظة.", "Visible evidence":"ما يظهر في الصورة", "No reliable visual evidence identified.":"لم يُرصد دليل بصري موثوق.", "Possible issues":"أعطال محتملة", "None supported by the photo alone.":"لا يمكن ترجيح عطل من الصورة وحدها.", "Suggested checks":"فحوصات مقترحة", "Not verified":"ما لم يُتحقق منه", "Background source":"مصدر للمعلومات العامة", "Guided troubleshooting":"تشخيص تفاعلي",
  "Inspection complete":"اكتملت الأسئلة", "Diagnostic report":"تقرير التشخيص", "Live cause assessment":"تقييم الأسباب المحتملة", "Next check:":"الفحص التالي:", "Evidence":"الأدلة", "Source and limits":"المصدر وحدود التقييم", "Save report":"حفظ التقرير", "Print / Save PDF":"طباعة / حفظ PDF", "Start again":"بدء فحص جديد", "Saved reports":"التقارير المحفوظة",
  "YOUR PRINTING COMPANION":"مساعد الطباعة", "Make your next":"اجعل طباعتك القادمة", "print a better one.":"أفضل.", "Get clear answers about materials, print settings, troubleshooting, and costs—all in one place.":"إجابات واضحة عن الخامات والإعدادات والمشكلات والتكاليف في مكان واحد.", "What can I help you with?":"كيف أساعدك؟", "Choose a question to get started":"اختر سؤالًا للبدء",
  "Material compatibility":"توافق الخامة", "Estimate print cost":"تقدير تكلفة الطباعة", "Troubleshoot a print":"تشخيص مشكلة طباعة", "Plan production":"تخطيط الإنتاج", "You":"أنت", "Sources":"المصادر", "Finding the answer...":"جارٍ البحث عن الإجابة...", "Chat history could not be saved in this browser.":"تعذر حفظ سجل المحادثات في هذا المتصفح.", "Ask a question":"اكتب سؤالك", "Ask about your next print...":"اسأل عن طباعتك القادمة...", "Send":"إرسال", "Enter to send · Shift + Enter for a new line":"Enter للإرسال · Shift + Enter لسطر جديد", "Check sources before printing":"تحقق من المصادر قبل الطباعة",
  "yes":"نعم", "no":"لا", "unknown":"لا أعلم", "supported":"تدعمه الملاحظة", "less likely":"أقل احتمالًا", "unverified":"لم يُتحقق منه", "stringing":"تنسيل الخامة", "bed adhesion":"التصاق السطح", "under-extrusion":"نقص البثق", "warping":"التواء القطعة", "layer shifting":"انزياح الطبقات", "low":"منخفضة", "medium":"متوسطة",
  "The request failed.":"فشل الطلب.", "Could not reach the assistant. Check that the server is running and try again.":"تعذر الاتصال بالمساعد. تأكد من تشغيل الخادم وحاول مجددًا.", "Diagnosis unavailable":"خدمة التشخيص غير متاحة", "Choose a JPEG, PNG, or WebP image under 5 MB.":"اختر صورة JPEG أو PNG أو WebP بحجم أقل من 5 ميجابايت.", "Image analysis failed.":"فشل تحليل الصورة.", "Browser storage is unavailable. Use Print / Save PDF instead.":"التخزين في المتصفح غير متاح. استخدم طباعة / حفظ PDF.",
};
export function translate(key, language) { return language === "ar" ? (translations[key] || key) : key; }
export const suggestionsByLanguage = {
  en: [
    ["Material compatibility", "Is ABS recommended for the Bambu Lab A1 Combo?"],
    ["Estimate print cost", "I printed a 28 gram PLA part on an A1 Combo. The 1 kg spool costs 90 SAR. What is the filament cost, excluding electricity?"],
    ["Troubleshoot a print", "My Bambu Lab A1 Combo prints PLA with stringing between the parts. What could cause it?"],
    ["Plan production", "I want to print 10 parts. Each weighs 28 grams and takes 2 hours. A 1 kg spool costs 90 SAR, and I will sell each part for 10 SAR. Calculate production and profit."],
  ],
  ar: [
    ["توافق الخامة", "هل تنصح بطباعة ABS على طابعة Bambu Lab A1 Combo؟"],
    ["تقدير تكلفة الطباعة", "طبعت قطعة PLA وزنها 28 جرامًا على A1 Combo. سعر بكرة 1 كجم 90 ريالًا. كم تكلفة الخامة فقط دون الكهرباء؟"],
    ["تشخيص مشكلة طباعة", "طابعة Bambu Lab A1 Combo تطبع PLA مع خيوط بين القطع. ما الأسباب المحتملة؟"],
    ["تخطيط الإنتاج", "أريد طباعة 10 قطع، وزن كل قطعة 28 جرامًا وتستغرق ساعتين. سعر بكرة 1 كجم 90 ريالًا وسأبيع القطعة بـ10 ريالات. احسب الإنتاج والربح."],
  ],
};
