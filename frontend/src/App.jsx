import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { translate, suggestionsByLanguage } from "./i18n";
import { loadSavedReports, saveDiagnosticReport } from "./reportStorage";
const SmartPrinterMap = lazy(() => import("./SmartPrinterMap"));

const suggestions = [
  { icon: "◇", title: "Material compatibility", text: "Is ABS recommended for the Bambu Lab A1 Combo?" },
  { icon: "▦", title: "Estimate print cost", text: "I printed a 28 gram PLA part on an A1 Combo for 4 hours. The 1 kg spool costs 90 SAR. What is the estimated cost including electricity?" },
  { icon: "⌁", title: "Troubleshoot a print", text: "My Bambu Lab A1 Combo prints PLA with stringing between the parts. What could cause it?" },
  { icon: "◷", title: "Plan production", text: "I want to print 10 parts. Each weighs 28 grams and takes 2 hours. A 1 kg spool costs 90 SAR, and I will sell each part for 10 SAR. Calculate production and profit." },
];

const STORAGE_KEY = "maker-agent-conversations";

async function readResponse(response, language, valid) {
  const text = await response.text();
  let data;
  try { data = JSON.parse(text); } catch {
    throw new Error(language === "ar" ? "الخادم غير جاهز أو أعاد استجابة غير مكتملة. انتظر قليلًا وحاول مجددًا." : "The server is not ready or returned an incomplete response. Please wait and try again.");
  }
  if (!response.ok) throw new Error(data?.error || (language === "ar" ? "تعذر تنفيذ الطلب. حاول مجددًا." : "The request failed. Please try again."));
  if (!data || typeof data !== "object" || Array.isArray(data) || !valid(data)) {
    throw new Error(language === "ar" ? "أعاد الخادم استجابة غير مكتملة. حاول مجددًا." : "The server returned an incomplete response. Please try again.");
  }
  return data;
}

function loadConversations() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(saved) ? saved.filter(chat =>
      chat && typeof chat.id === "string" && Array.isArray(chat.messages) && Array.isArray(chat.history)
    ) : [];
  } catch {
    return [];
  }
}

function AnswerText({ text }) {
  const parts = String(text).split(/(\[[^\]]+\]\(https?:\/\/[^\s)]+\)|https?:\/\/[^\s)]+|\*\*[^*\n]+\*\*)/g);
  return <div className="answer-text" dir="auto">{parts.map((part, index) => {
    const markdown = part.match(/^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/);
    if (/^\*\*[^*\n]+\*\*$/.test(part)) return <strong key={index}>{part.slice(2, -2)}</strong>;
    if (markdown) return <a key={index} href={markdown[2]} target="_blank" rel="noreferrer">{markdown[1]}</a>;
    if (/^https?:\/\//.test(part)) return <a key={index} href={part} target="_blank" rel="noreferrer">{part}</a>;
    return part;
  })}</div>;
}

export default function App() {
  const reduceMotion = useReducedMotion();
  const [language, setLanguage] = useState(() => localStorage.getItem("maker-language") === "ar" ? "ar" : "en");
  const [theme, setTheme] = useState(() => {
    try { return localStorage.getItem("maker-theme") === "light" ? "light" : "dark"; }
    catch { return "dark"; }
  });
  const t = key => translate(key, language);
  const [conversations, setConversations] = useState(loadConversations);
  const [activeId, setActiveId] = useState(null);
  const [historyOpen, setHistoryOpen] = useState(false);
  const [storageError, setStorageError] = useState(false);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [diagnosis, setDiagnosis] = useState(null);
  const [diagnosisError, setDiagnosisError] = useState("");
  const [visual, setVisual] = useState(null);
  const visualFile = useRef(null);
  const [visualBusy, setVisualBusy] = useState(false);
  const [imageUrl, setImageUrl] = useState("");
  const [savedReports, setSavedReports] = useState(loadSavedReports);
  const [checkedIds, setCheckedIds] = useState([]);
  const [mapVisible, setMapVisible] = useState(false);
  const mapAnchorRef = useRef(null);
  const endRef = useRef(null);
  const inputRef = useRef(null);
  const busyRef = useRef(false);
  const diagnosisRequest = useRef(0);
  const current = conversations.find(chat => chat.id === activeId);
  const messages = current?.messages || [];
  const history = current?.history || [];

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(conversations));
      setStorageError(false);
    } catch {
      setStorageError(true);
    }
  }, [conversations]);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }); }, [messages, busy]);
  useEffect(() => { document.documentElement.lang = language; document.documentElement.dir = language === "ar" ? "rtl" : "ltr"; localStorage.setItem("maker-language", language); }, [language]);
  useEffect(() => {
    try { localStorage.setItem("maker-theme", theme); } catch { /* Keep the selected theme for this session. */ }
  }, [theme]);
  useEffect(() => {
    if (!mapAnchorRef.current) return;
    if (!globalThis.IntersectionObserver) { setMapVisible(true); return; }
    const observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) { setMapVisible(true); observer.disconnect(); }
    }, { root: document.querySelector(".main"), rootMargin: "350px" });
    observer.observe(mapAnchorRef.current);
    return () => observer.disconnect();
  }, []);

  async function ask(question) {
    const clean = question.trim();
    if (!clean || busyRef.current) return;
    busyRef.current = true;
    setBusy(true);
    setInput("");
    const chatId = activeId || crypto.randomUUID();
    const message = { id: crypto.randomUUID(), role: "user", text: clean };
    setActiveId(chatId);
    setConversations(currentChats => {
      const existing = currentChats.find(chat => chat.id === chatId);
      const chat = existing || { id: chatId, title: clean.slice(0, 65), messages: [], history: [] };
      const updated = { ...chat, messages: [...chat.messages, message], updatedAt: Date.now() };
      return [updated, ...currentChats.filter(item => item.id !== chatId)];
    });
    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: clean, history, language }),
      });
      const data = await readResponse(response, language, data => typeof data.answer === "string" && !!data.answer.trim() && Array.isArray(data.history));
      const answer = {
        id: crypto.randomUUID(), role: "assistant", text: data.answer,
        sources: data.sources || [], tools: data.tools || [], seconds: data.seconds,
      };
      setConversations(currentChats => currentChats.map(chat => chat.id === chatId
        ? { ...chat, history: data.history || [], messages: [...chat.messages, answer], updatedAt: Date.now() }
        : chat));
    } catch (error) {
      const failure = {
        id: crypto.randomUUID(), role: "assistant", error: true,
        text: error.message || t("Could not reach the assistant. Check that the server is running and try again."),
      };
      setConversations(currentChats => currentChats.map(chat => chat.id === chatId
        ? { ...chat, messages: [...chat.messages, failure], updatedAt: Date.now() }
        : chat));
    } finally {
      busyRef.current = false;
      setBusy(false);
      inputRef.current?.focus();
    }
  }
  function newChat() {
    if (busyRef.current) return;
    setActiveId(null); setHistoryOpen(false); setInput(""); inputRef.current?.focus();
  }
  async function advanceDiagnosis(answers = [], issue = diagnosis?.issue || "stringing") {
    if (!answers.length && issue !== diagnosis?.issue) setCheckedIds([]);
    const requestId = ++diagnosisRequest.current;
    const resultLanguage = answers.length && diagnosis?.language ? diagnosis.language : language;
    setDiagnosisError("");
    try {
      const response = await fetch("/api/diagnosis", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ printer: "Creality K1C", material: "PLA", issue, answers, language: resultLanguage }) });
      const data = await readResponse(response, resultLanguage, data => Array.isArray(data.candidates) && Array.isArray(data.evidence) && Array.isArray(data.sources) && typeof data.complete === "boolean" && Number.isInteger(data.total_questions));
      if (requestId === diagnosisRequest.current) setDiagnosis({ ...data, answers, issue, language: resultLanguage });
    } catch (error) { if (requestId === diagnosisRequest.current) setDiagnosisError(error.message); }
  }
  async function inspectImage(file) {
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type) || file.size > 5 * 1024 * 1024) {
      setDiagnosisError(t("Choose a JPEG, PNG, or WebP image under 5 MB.")); return;
    }
    if (file !== visualFile.current) {
      diagnosisRequest.current++;
      setDiagnosis(null);
      setVisual(null);
      setImageUrl("");
      setCheckedIds([]);
    }
    visualFile.current = file;
    setVisualBusy(true); setDiagnosisError("");
    try {
      const encoded = await new Promise((resolve, reject) => { const reader = new FileReader(); reader.onload = () => resolve(reader.result.split(",")[1]); reader.onerror = reject; reader.readAsDataURL(file); });
      const response = await fetch("/api/visual-diagnosis", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ printer: "Creality K1C", mime: file.type, image: encoded, language }) });
      const data = await readResponse(response, language, data => ["visible_evidence", "suspected_issues", "regions", "recommended_checks", "uncertainties", "sources"].every(key => Array.isArray(data[key])) && typeof data.disclaimer === "string");
      setImageUrl(URL.createObjectURL(file)); setVisual(data);
    } catch (error) { setDiagnosisError(error.message); }
    finally { setVisualBusy(false); }
  }
  function saveReport() {
    const report = { id: crypto.randomUUID(), savedAt: new Date().toISOString(), diagnosis, visual, checkedIds };
    const updated = saveDiagnosticReport(report, savedReports);
    if (!updated) { setDiagnosisError(t("Browser storage is unavailable. Use Print / Save PDF instead.")); return; }
    setSavedReports(updated); setDiagnosisError("");
  }
  return <div className="app" data-theme={theme} dir={language === "ar" ? "rtl" : "ltr"}>
    <header className="topbar">
      <div className="brand"><span className="brand-mark"><img src="/maker-logo.png" alt="" /></span><div><strong>Maker<span>Agent</span></strong><small>{t("YOUR 3D PRINTING ASSISTANT")}</small></div></div>
      <div className="header-actions">
        <button className="theme-button" onClick={() => setTheme(value => value === "dark" ? "light" : "dark")} aria-label={theme === "dark" ? (language === "ar" ? "تفعيل الوضع الفاتح" : "Switch to light mode") : (language === "ar" ? "تفعيل الوضع الداكن" : "Switch to dark mode")} title={theme === "dark" ? (language === "ar" ? "الوضع الفاتح" : "Light mode") : (language === "ar" ? "الوضع الداكن" : "Dark mode")}>
          <span aria-hidden="true">{theme === "dark" ? "☀" : "☾"}</span>
        </button>
        <button className="language-button" onClick={() => setLanguage(value => value === "ar" ? "en" : "ar")}>{language === "ar" ? "English" : "العربية"}</button>
        <button className="history-button" onClick={() => setHistoryOpen(open => !open)} aria-expanded={historyOpen} aria-controls="chat-history" disabled={busy}>{t("History")}</button>
        <button className="new-chat" onClick={newChat} disabled={busy}>＋ <span>{t("New chat")}</span></button>
      </div>
    </header>
    {historyOpen && <aside className="history-panel" id="chat-history" aria-label={t("Conversation history")}>
      <div className="history-heading"><strong>{t("Chat history")}</strong><button onClick={() => setHistoryOpen(false)} aria-label={t("Close history")}>×</button></div>
      {conversations.length === 0 ? <p className="history-empty">{t("Your conversations will appear here.")}</p> :
        <div className="history-list">{conversations.map(chat => <button key={chat.id} className={"history-item" + (chat.id === activeId ? " selected" : "")}
          onClick={() => { setActiveId(chat.id); setHistoryOpen(false); setInput(""); }}>
          <span dir="auto">{chat.title}</span>
          <small>{chat.updatedAt ? new Date(chat.updatedAt).toLocaleDateString() : ""}</small>
        </button>)}</div>}
      <p className="history-note">{t("Saved on this browser and device.")}</p>
    </aside>}
    <main className="main">
      <section className="hero" aria-labelledby="hero-title">
        <motion.div className="hero-content" initial={reduceMotion ? false : { opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.65 }}>
          <p className="hero-kicker">{language === "ar" ? "مساعدك للطباعة ثلاثية الأبعاد" : "YOUR 3D PRINTING ASSISTANT"}</p>
          <h1 id="hero-title">{language === "ar" ? <>من فكرة إلى قطعة،<br /><span>بثقة أكبر.</span></> : <>From idea to print,<br /><span>with more confidence.</span></>}</h1>
          <p className="hero-description">{language === "ar" ? "شخّص مشاكل الطباعة، اختر الخامة، واحسب تكلفة مشروعك في مكان واحد." : "Troubleshoot your prints, choose materials, and calculate your costs in one place."}</p>
          <div className="hero-actions"><a href="#diagnosis">{language === "ar" ? "ابدأ التشخيص" : "Start troubleshooting"} <span aria-hidden="true">↘</span></a><a href="#printer-map">{language === "ar" ? "استكشف الطابعة" : "Explore the printer"} <span aria-hidden="true">↘</span></a><a href="#assistant">{language === "ar" ? "اسأل المساعد" : "Ask the assistant"} <span aria-hidden="true">↗</span></a></div>
        </motion.div>
      </section>
      <motion.section id="diagnosis" className="diagnosis-panel" aria-label={t("Printer diagnosis workspace")} initial={false} whileInView={reduceMotion ? undefined : { opacity: [0.7, 1], y: [20, 0] }} viewport={{ once: true, amount: 0.1 }} transition={{ duration: 0.5 }}>
        <div className="diagnosis-heading"><div><small>{t("MAKER AGENT / INSPECTION DESK")}</small><h2>{t("Investigate your K1C")}</h2><p>{t("Upload a photo, inspect the visible evidence, then walk through targeted checks.")}</p></div><span className="diagnosis-status">{t("Evidence-led diagnosis")}</span></div>
        <div className="diagnosis-layout"><div className="diagnosis-column">
        <h3>{t("Visual inspection")}</h3><label className={"image-upload" + (visualBusy ? " is-busy" : "")}>
          <input type="file" accept="image/png,image/jpeg,image/webp" disabled={visualBusy} onChange={event => { inspectImage(event.target.files?.[0]); event.target.value = ""; }} />
          <span className="upload-icon" aria-hidden="true">{visualBusy ? <span className="upload-spinner" /> : <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round"><path d="M12 16V4m-4 4 4-4 4 4"/><path d="M5 15v3a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-3"/></svg>}</span>
          <span className="upload-copy"><strong>{t(visualBusy ? "Analyzing image…" : "Choose a printer or failed-print photo")}</strong><small>{t("JPEG, PNG or WebP · maximum 5 MB")}</small></span>
          <span className="upload-action" aria-hidden="true">{language === "ar" ? "اختيار صورة" : "Choose photo"}</span>
        </label>
        {visual && <div className="visual-result">
          {visual.language !== language && <div className="diagnosis-help">{language === "ar" ? "هذه النتيجة باللغة السابقة." : "This result is in the previous language."} {visualFile.current ? <button className="diagnosis-reset" disabled={visualBusy} onClick={() => inspectImage(visualFile.current)}>{language === "ar" ? "حلّل الصورة بالعربية" : "Analyze in English"}</button> : <span>{language === "ar" ? "ارفع الصورة مجددًا لتحليلها بالعربية." : "Upload the image again to analyze it in English."}</span>}</div>}
          {imageUrl ? <div className="annotated-image"><img src={imageUrl} alt={t("Uploaded printer inspection")} />{visual.regions.map((region, index) => <span key={index} className="image-region" style={{ left: `${region.x * 100}%`, top: `${region.y * 100}%`, width: `${region.width * 100}%`, height: `${region.height * 100}%` }} title={region.label}><i>{index + 1}</i></span>)}</div> : <p>{t("The photo is not saved with this report; its written findings are retained.")}</p>}
          {visual.regions.length > 0 && <><p>{language === "ar" ? "المناطق المظللة تقريبية؛ تحقق منها بنفسك." : "Highlighted regions are approximate; check them yourself."}</p><div className="region-list">{visual.regions.map((region, index) => <span key={index}>{index + 1}. {region.label}</span>)}</div></>}
          <h4>{t("Visible evidence")}</h4>{visual.visible_evidence.length ? visual.visible_evidence.map((item, i) => <p key={i}>{item}</p>) : <p>{t("No reliable visual evidence identified.")}</p>}
          <h4>{t("Possible issues")}</h4>{visual.suspected_issues.length ? visual.suspected_issues.map((item, i) => <p key={i}>{item.issue} · {t(item.confidence)} — {item.reason}</p>) : <p>{t("None supported by the photo alone.")}</p>}
          <h4>{t("Suggested checks")}</h4>{visual.recommended_checks.map((item, i) => <p key={i}>{item}</p>)}
          {visual.uncertainties.length > 0 && <><h4>{t("Not verified")}</h4>{visual.uncertainties.map((item, i) => <p key={i}>{item}</p>)}</>}
          {visual.sources.length > 0 && <><h4>{t("Background source")}</h4>{visual.sources.map((source, i) => <p key={i}>{source.url ? <a href={source.url} target="_blank" rel="noreferrer">{source.title}</a> : source.title} · {source.scope}</p>)}</>}
          <p className="diagnosis-caution">{visual.disclaimer}</p>
          <a className="map-report-link" href="#printer-map">{language === "ar" ? "اعرض المكونات المرتبطة على الخريطة ↗" : "See related parts on the map ↗"}</a>
          {visual.issue_category && <button className="diagnosis-primary" onClick={() => document.querySelector('.diagnosis-column:last-child')?.scrollIntoView({ behavior: 'smooth', block: 'start' })}>{language === "ar" ? "اختر المشكلة لبدء الأسئلة" : "Choose an issue to begin the questions"} →</button>}
        </div>}
        </div><div className="diagnosis-column"><h3>{t("Guided troubleshooting")}</h3>
        {!diagnosis ? <div className="diagnosis-actions">{Object.keys({ stringing: 1, "bed adhesion": 1, "under-extrusion": 1, warping: 1, "layer shifting": 1 }).map(issue =>
          <button key={issue} onClick={() => advanceDiagnosis([], issue)}>{t(issue)}</button>)}</div> : <>
          <p><b>{t(diagnosis.issue)}</b> · {diagnosis.complete ? t("Inspection complete") : (language === "ar" ? `السؤال ${diagnosis.question_number} من ${diagnosis.total_questions}` : `Question ${diagnosis.question_number} of ${diagnosis.total_questions}`)}</p><div className="diagnosis-progress"><span style={{width:`${diagnosis.answers.length / diagnosis.total_questions * 100}%`}} /></div>
          {diagnosis.next_question && <><p><strong>{diagnosis.next_question}</strong></p>{diagnosis.next_help && <p className="diagnosis-help">{diagnosis.next_help}</p>}<p className="diagnosis-hint">{language === "ar" ? "إذا لم تتأكد، اختر «لا أعلم»." : "Not sure? Choose Unknown."}</p><div className="diagnosis-actions">{["yes", "no", "unknown"].map(answer =>
            <button key={answer} onClick={() => advanceDiagnosis([...diagnosis.answers, answer])}>{t(answer)}</button>)}</div></>}
          {diagnosis.candidates?.length > 0 && <div className="diagnosis-report"><strong>{t(diagnosis.complete ? "Diagnostic report" : "Live cause assessment")}</strong><p>Creality K1C · PLA · {t(diagnosis.issue)}</p>
            {diagnosis.candidates.map((item, index) => <div className="candidate" key={index}><span className={`candidate-status ${item.status.replace(" ", "-")}`}>{t(item.status)}</span><b>{item.cause}</b><p><b>{language === "ar" ? "وش تسوي؟" : "What to do:"}</b> {item.check}</p></div>)}
            <h4>{t("Evidence")}</h4>{diagnosis.evidence.map((item, index) => <p key={index}>{item.observation} — <b>{t(item.response)}</b> ({item.origin})</p>)}
            <h4>{t("Source and limits")}</h4>{diagnosis.sources.map((source, index) => <p key={index}>{source.url ? <a href={source.url} target="_blank" rel="noreferrer">{source.title}</a> : source.title} · {source.scope}</p>)}<p>{diagnosis.limitations}</p>
            <a className="map-report-link" href="#printer-map">{language === "ar" ? "اعرض المكونات المرتبطة على الخريطة ↗" : "See related parts on the map ↗"}</a>
            {diagnosis.complete && <div className="report-actions"><button onClick={saveReport}>{t("Save report")}</button><button onClick={() => window.print()}>{t("Print / Save PDF")}</button></div>}</div>}
          <button className="diagnosis-reset" onClick={() => { diagnosisRequest.current++; setDiagnosis(null); }}>{t("Start again")}</button>
        </>}
        {savedReports.length > 0 && <details className="saved-reports"><summary>{t("Saved reports")} ({savedReports.length})</summary>{savedReports.map(report => <button key={report.id} onClick={() => { diagnosisRequest.current++; visualFile.current = null; setDiagnosis(report.diagnosis); setVisual(report.visual); setImageUrl(""); setCheckedIds(Array.isArray(report.checkedIds) ? report.checkedIds : []); }}>{new Date(report.savedAt).toLocaleString(language === "ar" ? "ar-SA" : "en-US")} · {t(report.diagnosis?.issue)}</button>)}</details>}
        </div></div>
        {diagnosisError && <p role="alert">{diagnosisError}</p>}
      </motion.section>
      <div id="printer-map" ref={mapAnchorRef} className="map-anchor">
        {mapVisible ? <Suspense fallback={<div className="map-deferred">{language === "ar" ? "جارٍ تجهيز خريطة الطابعة…" : "Preparing the printer map…"}</div>}>
          <SmartPrinterMap language={language} theme={theme} diagnosis={diagnosis} visual={visual} checkedIds={checkedIds} onCheckedChange={setCheckedIds} />
        </Suspense> : <div className="map-deferred" aria-hidden="true" />}
      </div>
      <motion.div id="assistant" className={"conversation" + (messages.length ? " conversation-active" : "")} initial={false} whileInView={reduceMotion ? undefined : { opacity: [0.7, 1], y: [18, 0] }} viewport={{ once: true, amount: 0.1 }} transition={{ duration: 0.5 }}>
        {!messages.length ? <section className="welcome">
          <div className="eyebrow"><span className="spark">✦</span> {t("YOUR PRINTING COMPANION")}</div>
          <h1>{t("Make your next")}<br /><span>{t("print a better one.")}</span></h1>
          <p className="lead">{t("Get clear answers about materials, print settings, troubleshooting, and costs—all in one place.")}</p>
          <div className="section-heading"><h2>{t("What can I help you with?")}</h2><span>{t("Choose a question to get started")}</span></div>
          <div className="suggestions">{suggestionsByLanguage[language].map(([title, question], index) => <button key={title} onClick={() => ask(question)} disabled={busy}><span className="suggest-icon">{suggestions[index].icon}</span><span><strong>{title}</strong><small>{question}</small></span><span className="suggest-plus">+</span></button>)}</div>
        </section> : <section className="messages" aria-live="polite">
          {messages.map(message => <article className={"message " + message.role + (message.error ? " error" : "")} key={message.id}>
            <div className="avatar">{message.role === "user" ? "Y" : "M"}</div><div className="message-body">
              <div className="message-label">{message.role === "user" ? t("You") : "Maker Agent"}</div><AnswerText text={message.text} />
              {message.sources?.length > 0 && <details className="source-details"><summary>{t("Sources")} ({message.sources.length})</summary>{message.sources.map(source => <div className="source" key={source.id}><strong>{source.id}</strong><AnswerText text={source.text} /></div>)}</details>}
              {message.seconds !== undefined && <div className="message-meta">{message.seconds} {language === "ar" ? "ثانية" : "sec"} {message.tools?.length ? " · " + message.tools.join(" · ") : ""}</div>}
            </div></article>)}
          {busy && <div className="working" role="status"><span className="spinner" /> {t("Finding the answer...")}</div>}
          <div ref={endRef} />
        </section>}
      </motion.div>
      <div className="composer-wrap">{storageError && <p className="storage-error" role="alert">{t("Chat history could not be saved in this browser.")}</p>}<form className="composer" onSubmit={event => { event.preventDefault(); ask(input); }}>
        <label className="sr-only" htmlFor="question">{t("Ask a question")}</label>
        <textarea ref={inputRef} id="question" dir="auto" value={input} onChange={event => setInput(event.target.value)} onKeyDown={event => { if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) { event.preventDefault(); ask(input); } }} placeholder={t("Ask about your next print...")} rows="1" />
        <button type="submit" disabled={busy || !input.trim()}>{t("Send")} <span>↑</span></button>
      </form><div className="composer-foot"><span>{t("Enter to send · Shift + Enter for a new line")}</span><span>{t("Check sources before printing")}</span></div></div>
    </main>
  </div>;
}
