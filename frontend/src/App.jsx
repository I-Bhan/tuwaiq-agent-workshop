import { useEffect, useRef, useState } from "react";

const suggestions = [
  { icon: "◇", title: "Material compatibility", text: "Is ABS recommended for the Bambu Lab A1 Combo?" },
  { icon: "▦", title: "Estimate print cost", text: "I printed a 28 gram PLA part on an A1 Combo for 4 hours. The 1 kg spool costs 90 SAR. What is the estimated cost including electricity?" },
  { icon: "⌁", title: "Troubleshoot a print", text: "My Bambu Lab A1 Combo prints PLA with stringing between the parts. What could cause it?" },
  { icon: "◷", title: "Plan production", text: "I want to print 10 parts. Each weighs 28 grams and takes 2 hours. A 1 kg spool costs 90 SAR, and I will sell each part for 10 SAR. Calculate production and profit." },
];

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
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);
  const inputRef = useRef(null);
  const busyRef = useRef(false);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }); }, [messages, busy]);

  async function ask(question) {
    const clean = question.trim();
    if (!clean || busyRef.current) return;
    busyRef.current = true;
    setBusy(true);
    setInput("");
    setMessages(current => [...current, { id: crypto.randomUUID(), role: "user", text: clean }]);
    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: clean, history }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "The request failed.");
      setHistory(data.history || []);
      setMessages(current => [...current, {
        id: crypto.randomUUID(), role: "assistant", text: data.answer,
        sources: data.sources || [], tools: data.tools || [], seconds: data.seconds,
      }]);
    } catch (error) {
      setMessages(current => [...current, {
        id: crypto.randomUUID(), role: "assistant", error: true,
        text: "Could not reach the assistant. Check that the server is running and try again.",
      }]);
    } finally {
      busyRef.current = false;
      setBusy(false);
      inputRef.current?.focus();
    }
  }
  function newChat() {
    if (busyRef.current) return;
    setMessages([]); setHistory([]); setInput(""); inputRef.current?.focus();
  }
  return <div className="app">
    <header className="topbar">
      <div className="brand"><span className="brand-mark">M</span><div><strong>Maker<span>Agent</span></strong><small>YOUR 3D PRINTING ASSISTANT</small></div></div>
      <button className="new-chat" onClick={newChat} disabled={busy}>＋ <span>New chat</span></button>
    </header>
    <main className="main">
      <div className="conversation">
        {!messages.length ? <section className="welcome">
          <div className="eyebrow"><span className="spark">✦</span> YOUR PRINTING COMPANION</div>
          <h1>Make your next<br /><span>print a better one.</span></h1>
          <p className="lead">Get clear answers about materials, print settings, troubleshooting, and costs—all in one place.</p>
          <div className="section-heading"><h2>What can I help you with?</h2><span>Choose a question to get started</span></div>
          <div className="suggestions">{suggestions.map(item => <button key={item.title} onClick={() => ask(item.text)} disabled={busy}><span className="suggest-icon">{item.icon}</span><span><strong>{item.title}</strong><small>{item.text}</small></span><span className="suggest-plus">+</span></button>)}</div>
        </section> : <section className="messages" aria-live="polite">
          {messages.map(message => <article className={"message " + message.role + (message.error ? " error" : "")} key={message.id}>
            <div className="avatar">{message.role === "user" ? "Y" : "M"}</div><div className="message-body">
              <div className="message-label">{message.role === "user" ? "You" : "Maker Agent"}</div><AnswerText text={message.text} />
              {message.sources?.length > 0 && <details className="source-details"><summary>Sources ({message.sources.length})</summary>{message.sources.map(source => <div className="source" key={source.id}><strong>{source.id}</strong><AnswerText text={source.text} /></div>)}</details>}
              {message.seconds !== undefined && <div className="message-meta">{message.seconds} sec {message.tools?.length ? " · " + message.tools.join(" · ") : ""}</div>}
            </div></article>)}
          {busy && <div className="working" role="status"><span className="spinner" /> Finding the answer...</div>}
          <div ref={endRef} />
        </section>}
      </div>
      <div className="composer-wrap"><form className="composer" onSubmit={event => { event.preventDefault(); ask(input); }}>
        <label className="sr-only" htmlFor="question">Ask a question</label>
        <textarea ref={inputRef} id="question" dir="auto" value={input} onChange={event => setInput(event.target.value)} onKeyDown={event => { if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) { event.preventDefault(); ask(input); } }} placeholder="Ask about your next print..." rows="1" />
        <button type="submit" disabled={busy || !input.trim()}>Send <span>↑</span></button>
      </form><div className="composer-foot"><span>Enter to send · Shift + Enter for a new line</span><span>Check sources before printing</span></div></div>
    </main>
  </div>;
}
