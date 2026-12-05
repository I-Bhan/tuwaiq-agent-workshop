import { Component, useEffect, useMemo, useRef, useState } from "react";
import { Canvas } from "@react-three/fiber";
import PrinterScene from "./PrinterScene";

import "./smartPrinterMap.css";

const copy = {
  ar: {
    eyebrow: "SMART PRINTER MAP / K1C", title: "تعرّف على طابعتك، قطعةً قطعة.",
    intro: "اختر قطعة من المجسم أو القائمة. تتغير حالتها بحسب ملاحظات الصورة وإجاباتك، ولا تعرض قياسًا مباشرًا من الطابعة.",
    schematic: "مجسم توضيحي لـ K1C، وليس نموذج CAD مطابقًا أو توأمًا رقميًا.",
    selected: "القطعة المختارة", function: "وظيفتها", issues: "أعطال قد ترتبط بها", symptoms: "علامات محتملة",
    check: "فحص آمن للمبتدئ", sources: "المراجع", sourceScope: "المصدر يشرح المكون ولا يؤكد حالته في طابعتك.",
    noSelection: "اختر قطعة من القائمة أو المجسم لعرض المعلومات.",
    loading: "جارٍ تجهيز خريطة الطابعة…", error: "تعذر تحميل الخريطة. شغّل الخادم وحاول مجددًا.", retry: "إعادة المحاولة",
    reset: "إعادة الكاميرا", explode: "فصل الأجزاء", assemble: "تجميع الأجزاء", fallback: "العرض ثلاثي الأبعاد غير متاح هنا؛ استخدم قائمة المكونات.",
    mark: "فحصت هذه القطعة بنفسي", markHint: "هذا يسجل إفادتك فقط، ولا يعني أنها سليمة أو تالفة.",
    rag: "ابحث في مراجع K1C", ragLoading: "جارٍ البحث في المستندات…", ragEmpty: "لم أجد مقتطفًا كافيًا لهذا المكون. راجع دليل K1C مباشرة.",
    suspected: "مشتبه به", needs_inspection: "يحتاج إلى فحص", user_checked: "أفدت أنك فحصته", not_assessed: "لم يُقيّم",
    visual_category: "من فئة تحليل الصورة", visual_signal: "من ملاحظة مرئية محددة", issue_category: "من نوع المشكلة المختار", user_reported_symptom: "من إجابتك عن العَرَض", user_reported_check: "فحص سجّلته أنت", none: "لا توجد أدلة لهذا المكون",
    legend: "معاني الحالات", help: "اسحب للدوران · حرّك العجلة للتقريب · اضغط بالزر الأيمن للتحريك",
  },
  en: {
    eyebrow: "SMART PRINTER MAP / K1C", title: "Know your printer, part by part.",
    intro: "Select a part in the model or list. Its state reflects photo findings and your answers, not live measurements from the printer.",
    schematic: "Illustrative K1C schematic, not a dimensionally exact CAD model or digital twin.",
    selected: "Selected part", function: "What it does", issues: "Possible related issues", symptoms: "Possible signs",
    check: "Beginner-safe check", sources: "References", sourceScope: "A source explains the part; it does not confirm its condition in your printer.",
    noSelection: "Select a part from the list or model to see its details.",
    loading: "Preparing the printer map…", error: "The map could not load. Check the server and try again.", retry: "Try again",
    reset: "Reset camera", explode: "Separate parts", assemble: "Assemble parts", fallback: "3D is unavailable here; use the component list.",
    mark: "I checked this part myself", markHint: "This records your report only; it does not mean the part is good or damaged.",
    rag: "Search K1C references", ragLoading: "Searching documents…", ragEmpty: "No reliable excerpt was found for this part. Open the K1C manual directly.",
    suspected: "Suspected", needs_inspection: "Needs inspection", user_checked: "You checked it", not_assessed: "Not assessed",
    visual_category: "From photo category", visual_signal: "From a specific visible sign", issue_category: "From selected issue", user_reported_symptom: "From your reported symptom", user_reported_check: "Check you reported", none: "No evidence for this part",
    legend: "State key", help: "Drag to rotate · Scroll to zoom · Right drag to pan",
  },
};

class SceneBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() { return this.state.failed ? this.props.fallback : this.props.children; }
}

function webglAvailable() {
  try { const canvas = document.createElement("canvas"); return !!(canvas.getContext("webgl2") || canvas.getContext("webgl")); }
  catch { return false; }
}

export default function SmartPrinterMap({ language, theme, diagnosis, visual, checkedIds, onCheckedChange }) {
  const c = copy[language];
  const [map, setMap] = useState(null);
  const [selectedId, setSelectedId] = useState(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);
  const [exploded, setExploded] = useState(false);
  const [excerpts, setExcerpts] = useState(null);
  const [sourceBusy, setSourceBusy] = useState(false);
  const [sourceError, setSourceError] = useState(false);
  const [canRender3D] = useState(webglAvailable);
  const [cameraRequest, setCameraRequest] = useState(null);
  function selectPart(id) {
    setSelectedId(id);
    setCameraRequest({ id });
  }
  const sourceRequestRef = useRef(0);
  const selected = map?.components.find(item => item.id === selectedId);
  const statuses = useMemo(() => Object.fromEntries((map?.components || []).map(item => [item.id, item.status])), [map]);

  useEffect(() => {
    const controller = new AbortController();
    setBusy(true); setError("");
    fetch("/api/printer-map", { method: "POST", headers: { "Content-Type": "application/json" }, signal: controller.signal,
      body: JSON.stringify({ language, issue: diagnosis?.issue || null, answers: diagnosis?.answers || [],
        visual_issue: visual?.image_relevant === false ? null : visual?.issue_category || null,
        visual_signal: visual?.image_relevant === false ? null : visual?.visual_signal || null, checked_ids: checkedIds }) })
      .then(async response => { const data = await response.json(); if (!response.ok || !Array.isArray(data.components)) throw new Error(data.error || "Invalid map response"); return data; })
      .then(data => setMap(data))
      .catch(err => { if (err.name !== "AbortError") setError(c.error); })
      .finally(() => { if (!controller.signal.aborted) setBusy(false); });
    return () => controller.abort();
  }, [language, diagnosis, visual, checkedIds, retry]);

  useEffect(() => { sourceRequestRef.current++; setExcerpts(null); setSourceError(false); setSourceBusy(false); }, [selectedId, language]);

  async function loadSources() {
    if (!selectedId || sourceBusy) return;
    const requestId = ++sourceRequestRef.current;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 12000);
    setSourceBusy(true); setSourceError(false);
    try {
      const response = await fetch("/api/printer-map/source", { method: "POST", headers: { "Content-Type": "application/json" },
        signal: controller.signal, body: JSON.stringify({ component_id: selectedId, language }) });
      const data = await response.json();
      if (!response.ok || !Array.isArray(data.excerpts)) throw new Error("Source lookup failed");
      if (requestId === sourceRequestRef.current) setExcerpts(data.excerpts);
    } catch { if (requestId === sourceRequestRef.current) setSourceError(true); }
    finally { clearTimeout(timeout); if (requestId === sourceRequestRef.current) setSourceBusy(false); }
  }

  return <section className="printer-map" aria-labelledby="printer-map-title">
    <div className="map-heading"><div><small>{c.eyebrow}</small><h2 id="printer-map-title">{c.title}</h2><p>{c.intro}</p></div><span className="map-model-tag">K1C / INTERACTIVE</span></div>
    {error && !map ? <div className="map-error" role="alert">{error} <button onClick={() => setRetry(value => value + 1)}>{c.retry}</button></div> : <>
      <div className="map-layout">
        <div className="map-stage">
          {canRender3D ? <SceneBoundary fallback={<div className="map-fallback">{c.fallback}</div>}>
            <Canvas camera={{ position: [6, 4.1, 7.5], fov: 42, near: 0.025, far: 80 }} dpr={[1, 1.7]} frameloop="demand" gl={{ antialias: true, powerPreference: "low-power" }}>
              <PrinterScene selectedId={selectedId} statuses={statuses} onSelect={selectPart} exploded={exploded} request={cameraRequest} dark={theme === "dark"} />
            </Canvas>
          </SceneBoundary> : <div className="map-fallback">{c.fallback}</div>}
          <span className="map-stage-caption">{c.schematic}</span>
          <div className="map-controls"><button onClick={() => setCameraRequest({ id: null })}>{c.reset}</button><button aria-pressed={exploded} onClick={() => setExploded(value => !value)}>{exploded ? c.assemble : c.explode}</button></div>
          <p className="map-gesture">{c.help}</p>
        </div>
        <div className="map-sidebar">
          <div className="map-list" aria-label={language === "ar" ? "مكونات الطابعة" : "Printer components"}>
            {busy && !map ? <p role="status">{c.loading}</p> : (map?.components || []).map(item =>
              <button key={item.id} className={"map-part-button " + (selectedId === item.id ? "is-selected" : "")}
                onClick={() => selectPart(item.id)} aria-pressed={selectedId === item.id}>
                <span className={`map-status-dot ${item.status}`} aria-hidden="true" />
                <span className="map-part-name"><strong>{item.name}</strong>{item.name !== item.english_name && <small>{item.english_name}</small>}</span>
                <span className="map-part-state">{c[item.status]}</span>
              </button>)}
          </div>
          <div className="map-legend"><strong>{c.legend}</strong><div>{["suspected", "needs_inspection", "user_checked", "not_assessed"].map(status => <span key={status}><i className={`map-status-dot ${status}`} />{c[status]}</span>)}</div></div>
        </div>
      </div>
      <div className="map-detail" aria-live="polite">
        {selected ? <><div className="map-detail-top"><div><small>{c.selected} / {selected.id}</small><h3>{selected.name} {selected.name !== selected.english_name && <span>{selected.english_name}</span>}</h3></div><b className={`map-detail-status ${selected.status}`}>{c[selected.status]}</b></div>
          <p className="map-origin">{c[selected.origin]} · {map.disclaimer}</p>
          <div className="map-detail-grid"><div><small>{c.function}</small><p>{selected.function}</p></div><div><small>{c.issues}</small><p>{selected.possible_issues}</p></div><div><small>{c.symptoms}</small><p>{selected.possible_symptoms}</p></div><div><small>{c.check}</small><p>{selected.safe_check}</p></div></div>
          <label className="map-checked"><input type="checkbox" checked={checkedIds.includes(selected.id)} onChange={event => onCheckedChange(event.target.checked ? [...checkedIds, selected.id] : checkedIds.filter(id => id !== selected.id))} /><span><strong>{c.mark}</strong><small>{c.markHint}</small></span></label>
          <div className="map-sources"><small>{c.sources}</small>{selected.sources.map(source => <div className="map-source-item" key={source.url}><a href={source.url} target="_blank" rel="noreferrer">{source.title} ↗</a><span>{source.scope}</span></div>)}<p>{c.sourceScope}</p>
            <button onClick={loadSources} disabled={sourceBusy}>{sourceBusy ? c.ragLoading : c.rag}</button>
            {sourceError && <p role="alert">{c.ragEmpty}</p>}
            {excerpts && (excerpts.length ? excerpts.map(hit => <blockquote key={hit.id}>{hit.url ? <a href={hit.url} target="_blank" rel="noreferrer">{hit.source}</a> : <strong>{hit.source}</strong>}<p>{hit.text}</p></blockquote>) : <p>{c.ragEmpty}</p>)}
          </div>
        </> : <p className="map-empty">{c.noSelection}</p>}
      </div>
    </>}
  </section>;
}
