import {
  askQuestion as apiAskQuestion,
  uploadPDF,
  getDocuments,
  deleteDocument,
} from "./services/api";
import AuthScreen from "./AuthScreen";

import { observeAuthState, logoutUser } from "./services/auth";
import { useEffect, useMemo, useRef, useState } from "react";
import "./index.css";
import "./App.css";

/* ============================================================
   CONFIG — point this at your RAG backend
   Expected endpoints (change them below to match your API):
     GET  /health                -> 200 OK
     GET  /documents             -> {documents:[{filename, chunks, file_hash}]}
     DELETE /documents/{hash}
     POST /ask     {question}    -> {answer: string, sources?: [{filename, page?}]}
     POST /upload  (FormData "file")
   If the backend is unreachable the UI runs in demo mode.
   ============================================================ */
const API_URL = import.meta.env?.VITE_API_URL || "http://localhost:8000";
const BRAND = { name: "NEXUS AI", tagline: "Knowledge Assistant" };

/* ---------------- Icons (inline SVG, no dependencies) ---------------- */
const I = ({ children, size = 18, ...p }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    strokeWidth="1.9"
    strokeLinecap="round"
    strokeLinejoin="round"
    aria-hidden="true"
    {...p}
  >
    {children}
  </svg>
);
const Icon = {
  chat: (p) => (
    <I {...p}>
      <path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.5A8 8 0 1 1 21 12Z" />
    </I>
  ),
  book: (p) => (
    <I {...p}>
      <path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5Z" />
      <path d="M19 19v2H6" />
    </I>
  ),
  clock: (p) => (
    <I {...p}>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 2" />
    </I>
  ),
  plus: (p) => (
    <I {...p}>
      <path d="M12 5v14M5 12h14" />
    </I>
  ),
  send: (p) => (
    <I {...p}>
      <path d="M5 12h14M13 6l6 6-6 6" />
    </I>
  ),
  clip: (p) => (
    <I {...p}>
      <path d="m21 11-8.5 8.5a5 5 0 0 1-7-7L14 4a3.5 3.5 0 0 1 5 5l-8.5 8.5a2 2 0 0 1-3-3L15 7" />
    </I>
  ),
  file: (p) => (
    <I {...p}>
      <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z" />
      <path d="M14 3v5h5M9 13h6M9 17h6" />
    </I>
  ),
  search: (p) => (
    <I {...p}>
      <circle cx="11" cy="11" r="7" />
      <path d="m20 20-3.5-3.5" />
    </I>
  ),
  spark: (p) => (
    <I {...p}>
      <path d="m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3ZM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16Z" />
    </I>
  ),
  bolt: (p) => (
    <I {...p}>
      <path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z" />
    </I>
  ),
  help: (p) => (
    <I {...p}>
      <circle cx="12" cy="12" r="9" />
      <path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7M12 17h.01" />
    </I>
  ),
  gear: (p) => (
    <I {...p}>
      <circle cx="12" cy="12" r="3" />
      <path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1Z" />
    </I>
  ),
  sun: (p) => (
    <I {...p}>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
    </I>
  ),
  moon: (p) => (
    <I {...p}>
      <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z" />
    </I>
  ),
  copy: (p) => (
    <I {...p}>
      <rect x="9" y="9" width="12" height="12" rx="2" />
      <path d="M5 15V5a2 2 0 0 1 2-2h10" />
    </I>
  ),
  check: (p) => (
    <I {...p}>
      <path d="m5 12.5 4.5 4.5L19 7" />
    </I>
  ),
  menu: (p) => (
    <I {...p}>
      <path d="M4 7h16M4 12h16M4 17h16" />
    </I>
  ),
  upload: (p) => (
    <I {...p}>
      <path d="M12 16V4M7 9l5-5 5 5M4 20h16" />
    </I>
  ),
};

/* Brand mark: gradient brain/neural icon */
const Logo = ({ size = 40 }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 64 64"
    fill="none"
    aria-hidden="true"
  >
    <defs>
      <linearGradient id="lg" x1="8" y1="6" x2="56" y2="58">
        <stop stopColor="#1d8bff" />
        <stop offset="1" stopColor="#8b5cff" />
      </linearGradient>
    </defs>
    <path
      d="M32 10v44"
      stroke="url(#lg)"
      strokeWidth="3"
      strokeLinecap="round"
    />
    <path
      d="M32 14c-5-6-16-4-17 5-6 1-8 8-4 12-3 4-1 10 5 11 1 6 9 8 13 3M32 14c5-6 16-4 17 5 6 1 8 8 4 12 3 4 1 10-5 11-1 6-9 8-13 3"
      stroke="url(#lg)"
      strokeWidth="3.2"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <g fill="url(#lg)">
      <circle cx="22" cy="24" r="2.6" />
      <circle cx="42" cy="24" r="2.6" />
      <circle cx="21" cy="38" r="2.6" />
      <circle cx="43" cy="38" r="2.6" />
    </g>
    <path
      d="M22 24h10M42 24H32M21 38h11M43 38H32"
      stroke="url(#lg)"
      strokeWidth="2"
      strokeLinecap="round"
      opacity=".7"
    />
  </svg>
);

/* ---------------- Helpers ---------------- */
const uid = () => Math.random().toString(36).slice(2, 10);
const timeNow = () =>
  new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
const sizeFmt = (b) =>
  b > 1e6
    ? (b / 1e6).toFixed(1) + " MB"
    : Math.max(1, Math.round(b / 1e3)) + " KB";

const safeGet = (k, d) => {
  try {
    return localStorage.getItem(k) ?? d;
  } catch {
    return d;
  }
};
const safeSet = (k, v) => {
  try {
    localStorage.setItem(k, v);
  } catch {
    /* ignore */
  }
};

/* Tiny, safe markdown renderer: paragraphs, bullets, **bold**, `code` (no innerHTML) */
function inline(text) {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((t, i) => {
    if (t.startsWith("**") && t.endsWith("**"))
      return <strong key={i}>{t.slice(2, -2)}</strong>;
    if (t.startsWith("`") && t.endsWith("`"))
      return <code key={i}>{t.slice(1, -1)}</code>;
    return t;
  });
}
function Markdown({ text }) {
  const blocks = text.split(/\n{2,}/);
  return blocks.map((b, i) => {
    const lines = b.split("\n");
    if (lines.every((l) => /^\s*[-*•]\s+/.test(l))) {
      return (
        <ul key={i}>
          {lines.map((l, j) => (
            <li key={j}>{inline(l.replace(/^\s*[-*•]\s+/, ""))}</li>
          ))}
        </ul>
      );
    }
    return (
      <p key={i}>
        {lines.map((l, j) => (
          <span key={j}>
            {j > 0 && <br />}
            {inline(l)}
          </span>
        ))}
      </p>
    );
  });
}

/* ---------------- API ---------------- */

async function askAgent(question, history = [], signal) {
  const data = await apiAskQuestion(question, history, signal);

  const raw = data.sources ?? data.citations ?? [];

  const sources = raw.map((x) =>
    typeof x === "string"
      ? { name: x }
      : {
          name: x.name ?? x.filename ?? x.source ?? x.file ?? "Document",
          page: x.page ?? x.page_number,
        },
  );

  return {
    answer:
      data.answer ?? data.response ?? data.result ?? "No answer returned.",
    sources,
  };
}
const demoAnswer = (q) =>
  new Promise((r) =>
    setTimeout(
      () =>
        r({
          answer:
            `**Demo mode** — the backend at \`${API_URL}\` isn't reachable, so this is a sample reply to: “${q}”.\n\n` +
            "When connected, answers are grounded in your uploaded documents:\n- Retrieved passages are ranked by relevance\n- Every answer cites its source files\n- Follow-up questions keep the conversation context",
          sources: [
            { name: "Product_Overview.pdf", page: 4 },
            { name: "Policy_Handbook.pdf", page: 12 },
          ],
        }),
      1100,
    ),
  );

/* ---------------- Sub-components ---------------- */

function Sidebar({ view, setView, open, onClose, onNew, docCount, userEmail }) {
  const go = (v) => {
    setView(v);
    onClose();
  };

  return (
    <aside className={`sidebar ${open ? "open" : ""}`}>
      <div className="brand">
        <div className="brand-logo">
          <Logo size={26} />
        </div>
        <div>
          <div className="brand-name">{BRAND.name}</div>
          <div className="brand-sub">{BRAND.tagline}</div>
        </div>
      </div>

      <button
        className="btn-new"
        onClick={() => {
          onNew();
          onClose();
        }}
      >
        <Icon.plus size={17} /> New conversation
      </button>

      <div className="nav-label">WORKSPACE</div>

      <nav className="nav">
        <button
          className={`nav-item ${view === "chat" ? "active" : ""}`}
          onClick={() => go("chat")}
        >
          <Icon.chat /> Chat assistant
        </button>

        <button
          className={`nav-item ${view === "sources" ? "active" : ""}`}
          onClick={() => go("sources")}
        >
          <Icon.book /> Knowledge sources
          {docCount > 0 && <span className="badge">{docCount}</span>}
        </button>

        <button
          className={`nav-item ${view === "activity" ? "active" : ""}`}
          onClick={() => go("activity")}
        >
          <Icon.clock /> Recent activity
        </button>
      </nav>

      <div className="sidebar-foot">
        <button
          className={`nav-item ${view === "help" ? "active" : ""}`}
          onClick={() => go("help")}
        >
          <Icon.help /> Help &amp; support
        </button>

        <button
          className={`nav-item ${view === "settings" ? "active" : ""}`}
          onClick={() => go("settings")}
        >
          <Icon.gear /> Settings
        </button>

        <div className="user">
          <div className="avatar">
            {(userEmail || "U").charAt(0).toUpperCase()}
          </div>
          <div>
            <div className="user-name">{userEmail || "User"}</div>
            <div className="user-role">Nexus AI Account</div>
          </div>
        </div>
      </div>
    </aside>
  );
}

function Welcome({ onPick }) {
  const cards = [
    {
      t: "Search Documents",
      d: "Find specific information in your PDFs.",
      ic: <Icon.file />,
      c: "blue",
      q: "Find the key terms mentioned in my documents.",
    },
    {
      t: "Summarize Content",
      d: "Understand complex topics quickly.",
      ic: <Icon.spark />,
      c: "violet",
      q: "Summarize the main points of my documents.",
    },
    {
      t: "Explore Concepts",
      d: "Get answers grounded in your documents.",
      ic: <Icon.bolt />,
      c: "green",
      q: "Explain the core concepts covered in my documents.",
    },
  ];
  return (
    <div className="welcome">
      <div className="hero-logo">
        <Logo size={92} />
      </div>
      <h1 className="hero-title">
        Your Knowledge.
        <br />
        <span className="grad-text">One Conversation Away.</span>
      </h1>
      <p className="hero-sub">
        Ask questions across your documents and get intelligent, context-aware
        answers with cited sources.
      </p>
      <div className="cards">
        {cards.map((c) => (
          <button key={c.t} className="card" onClick={() => onPick(c.q)}>
            <div className={`card-ic ${c.c}`}>{c.ic}</div>
            <h3>{c.t}</h3>
            <p>{c.d}</p>
            <span className="card-go">
              <Icon.send size={14} />
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}

function Message({ m }) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(m.text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      /* ignore */
    }
  };
  const isUser = m.role === "user";
  return (
    <div className={`msg ${isUser ? "user" : "ai"}`}>
      <div className="msg-av">{isUser ? "AU" : <Logo size={20} />}</div>
      <div className="msg-body">
        <div className={`bubble ${m.error ? "error" : ""}`}>
          {m.pending ? (
            <span className="typing" aria-label="Thinking">
              <span />
              <span />
              <span />
            </span>
          ) : (
            <Markdown text={m.text} />
          )}
        </div>
        {!m.pending && m.sources?.length > 0 && (
          <div className="sources">
            {m.sources.map((s, i) => (
              <span className="chip" key={i}>
                <Icon.file size={13} />
                {s.name ?? s}
                {s.page != null && <em>· p.{s.page}</em>}
              </span>
            ))}
          </div>
        )}
        {!m.pending && (
          <div className="msg-meta">
            <span className="time">{m.time}</span>
            {!isUser && (
              <button className="tiny-btn" onClick={copy}>
                {copied ? <Icon.check size={14} /> : <Icon.copy size={14} />}{" "}
                {copied ? "Copied" : "Copy"}
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function Composer({ value, setValue, onSend, busy, onAttach }) {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 160) + "px";
  }, [value]);
  const key = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };
  return (
    <div className="composer-wrap">
      <div className="composer">
        <button
          className="attach"
          onClick={onAttach}
          aria-label="Attach documents"
        >
          <Icon.clip size={19} />
        </button>
        <textarea
          ref={ref}
          rows={1}
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={key}
          placeholder="Ask anything about your documents..."
          aria-label="Message"
        />
        <button
          className="send"
          onClick={onSend}
          disabled={busy || !value.trim()}
          aria-label="Send"
        >
          <Icon.send size={18} />
        </button>
      </div>
      <p className="disclaimer">
        AI can make mistakes. Verify important information against the cited
        sources.
      </p>
    </div>
  );
}

function Sources({ docs, onFiles, onDelete }) {
  const input = useRef(null);
  const [over, setOver] = useState(false);
  const drop = (e) => {
    e.preventDefault();
    setOver(false);
    onFiles([...e.dataTransfer.files]);
  };
  const chunks = docs.reduce((a, d) => a + (d.chunks || 0), 0);
  return (
    <div className="panel">
      <div className="panel-head">
        <div>
          <h2>Knowledge sources</h2>
          <p>Documents your assistant can search and cite.</p>
        </div>
        <button className="btn" onClick={() => input.current?.click()}>
          <Icon.upload size={16} /> Upload files
        </button>
      </div>
      <input
        ref={input}
        type="file"
        multiple
        accept=".pdf"
        hidden
        onChange={(e) => {
          onFiles([...e.target.files]);
          e.target.value = "";
        }}
      />
      <div
        className={`drop ${over ? "over" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={drop}
      >
        <div className="drop-ic">
          <Icon.upload size={24} />
        </div>
        <h3>Drag &amp; drop documents here</h3>
        <p>PDF files up to 20 MB — indexed automatically for retrieval.</p>
        <button className="btn ghost" onClick={() => input.current?.click()}>
          Browse files
        </button>
      </div>
      <div className="stats">
        <div className="stat">
          <span>Documents</span>
          <b>{docs.length}</b>
        </div>
        <div className="stat">
          <span>Indexed chunks</span>
          <b>{chunks.toLocaleString()}</b>
        </div>
        <div className="stat">
          <span>Status</span>
          <b>{docs.some((d) => d.busy) ? "Indexing…" : "Ready"}</b>
        </div>
      </div>
      <div className="list">
        {docs.length === 0 && (
          <div className="empty">
            No documents yet. Upload your first file to get started.
          </div>
        )}
        {docs.map((d) => (
          <div className="row" key={d.id}>
            <div className="row-ic">
              <Icon.file />
            </div>
            <div className="row-main">
              <div className="row-title">{d.name}</div>
              <div className="row-sub">
                {d.size ? sizeFmt(d.size) + " · " : ""}
                {d.chunks ? d.chunks + " chunks" : "added " + d.time}
              </div>
            </div>
            <span className={`pill ${d.busy ? "busy" : ""}`}>
              {d.busy ? "Indexing" : "Indexed"}
            </span>
            {!d.busy && (
              <button
                className="tiny-btn"
                onClick={() => onDelete(d)}
                aria-label="Delete"
              >
                Delete
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function Activity({ items, onOpen }) {
  return (
    <div className="panel">
      <div className="panel-head">
        <div>
          <h2>Recent activity</h2>
          <p>Your latest questions to the assistant.</p>
        </div>
      </div>
      <div className="list">
        {items.length === 0 && (
          <div className="empty">
            Nothing here yet. Ask your first question in the chat.
          </div>
        )}
        {items.map((a) => (
          <button
            className="row"
            key={a.id}
            onClick={() => onOpen(a.text)}
            style={{ textAlign: "left" }}
          >
            <div
              className="row-ic"
              style={{ background: "var(--brand-soft)", color: "var(--brand)" }}
            >
              <Icon.search />
            </div>
            <div className="row-main">
              <div className="row-title">{a.text}</div>
              <div className="row-sub">{a.time}</div>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}

function SettingsPage({ user, theme, setTheme, onLogout }) {
  return (
    <div className="panel">
      <div className="panel-head">
        <div>
          <h2>Settings</h2>
          <p>Manage your Nexus AI account and preferences.</p>
        </div>
      </div>

      <div className="settings-section">
        <h3>Account information</h3>
        <p>Signed-in account details.</p>

        <div className="row">
          <div className="row-ic">
            <Icon.help />
          </div>
          <div className="row-main">
            <div className="row-title">Email address</div>
            <div className="row-sub">{user?.email || "No email available"}</div>
          </div>
          <span className="pill">Authenticated</span>
        </div>

        <div className="row">
          <div className="row-ic">
            <Icon.check />
          </div>
          <div className="row-main">
            <div className="row-title">Account provider</div>
            <div className="row-sub">
              {user?.providerData?.[0]?.providerId || "Firebase"}
            </div>
          </div>
        </div>
      </div>

      <div className="settings-section">
        <h3>Appearance</h3>
        <p>Choose how Nexus AI looks on your device.</p>

        <div className="theme-options">
          <button
            className={`theme-option ${theme === "light" ? "selected" : ""}`}
            onClick={() => setTheme("light")}
          >
            <Icon.sun />
            <span>Light mode</span>
          </button>

          <button
            className={`theme-option ${theme === "dark" ? "selected" : ""}`}
            onClick={() => setTheme("dark")}
          >
            <Icon.moon />
            <span>Dark mode</span>
          </button>
        </div>
      </div>

      <div className="settings-section">
        <h3>Account actions</h3>
        <p>Manage your current session.</p>

        <button className="btn danger" onClick={onLogout}>
          Sign out of Nexus AI
        </button>
      </div>
    </div>
  );
}

function HelpPage({ user }) {
  const [openFaq, setOpenFaq] = useState(0);
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [feedbackStatus, setFeedbackStatus] = useState("");

  const faqs = [
    {
      question: "What is Nexus AI?",
      answer:
        "Nexus AI is a document-based knowledge assistant. Upload PDF documents and ask questions to receive answers based on their content.",
    },
    {
      question: "How do I upload a PDF?",
      answer:
        "Open Knowledge Sources, select Upload Files, choose your PDF, and wait for indexing to finish.",
    },
    {
      question: "How does document search work?",
      answer:
        "Nexus AI processes your PDFs, creates embeddings, and retrieves relevant information when you ask a question.",
    },
    {
      question: "Why can't I get an answer from my PDF?",
      answer:
        "Check that the PDF is uploaded and indexed successfully. Try asking a more specific question.",
    },
    {
      question: "Can I delete uploaded documents?",
      answer:
        "Yes. Open Knowledge Sources and select Delete next to the document you want to remove.",
    },
    {
      question: "Why is the backend showing offline?",
      answer:
        "Make sure your FastAPI backend is running and that your frontend API URL is correct.",
    },
    {
      question: "Are AI answers always accurate?",
      answer:
        "AI can make mistakes. Verify important information against the original document and its cited sources.",
    },
  ];

  const submitFeedback = (e) => {
    e.preventDefault();

    if (!subject.trim() || !message.trim()) {
      setFeedbackStatus("Please complete both fields.");
      return;
    }

    // Temporary frontend confirmation.
    // We will connect this to FastAPI in the next step.
    setFeedbackStatus(
      "Your feedback is ready. Backend submission will be connected next.",
    );

    setSubject("");
    setMessage("");
  };

  return (
    <div className="panel">
      <div className="panel-head">
        <div>
          <h2>Help & Support</h2>
          <p>Find answers and get assistance with Nexus AI.</p>
        </div>
      </div>

      <div className="help-banner">
        <div className="help-banner-icon">
          <Icon.help size={30} />
        </div>
        <div>
          <h3>How can we help you?</h3>
          <p>Explore guides and frequently asked questions below.</p>
        </div>
      </div>

      <div className="settings-section">
        <h3>Getting started</h3>
        <p>Follow these steps to use your knowledge assistant.</p>

        <div className="help-steps">
          {[
            [
              "01",
              "Upload your documents",
              "Navigate to Knowledge Sources and upload your PDF files.",
            ],
            [
              "02",
              "Wait for indexing",
              "Nexus AI processes your documents so their content can be searched.",
            ],
            [
              "03",
              "Ask questions",
              "Open Chat Assistant and ask questions about your uploaded documents.",
            ],
            [
              "04",
              "Review the sources",
              "Check cited document names and pages to verify answers.",
            ],
          ].map(([number, title, description]) => (
            <div className="help-step" key={number}>
              <span>{number}</span>
              <div>
                <h4>{title}</h4>
                <p>{description}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="settings-section">
        <h3>Frequently asked questions</h3>
        <p>Quick answers to common questions.</p>

        <div className="faq-list">
          {faqs.map((faq, index) => (
            <div className="faq-item" key={index}>
              <button
                className="faq-question"
                onClick={() => setOpenFaq(openFaq === index ? -1 : index)}
              >
                <span>{faq.question}</span>
                <span>{openFaq === index ? "−" : "+"}</span>
              </button>

              {openFaq === index && (
                <div className="faq-answer">{faq.answer}</div>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="settings-section">
        <h3>Contact support</h3>
        <p>Send feedback or report a problem with Nexus AI.</p>

        <form className="support-form" onSubmit={submitFeedback}>
          <label>Your account</label>
          <input type="email" value={user?.email || ""} readOnly />

          <label>Subject</label>
          <input
            type="text"
            placeholder="What do you need help with?"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            maxLength={120}
            required
          />

          <label>Message</label>
          <textarea
            placeholder="Describe your issue or feedback..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            rows={5}
            maxLength={2000}
            required
          />

          <button type="submit" className="btn">
            Submit feedback
          </button>

          {feedbackStatus && (
            <p className="feedback-status" role="status">
              {feedbackStatus}
            </p>
          )}
        </form>
      </div>
    </div>
  );
}

/* ---------------- App ---------------- */
export default function App() {
  const [view, setView] = useState("chat");
  const [navOpen, setNavOpen] = useState(false);
  const [theme, setTheme] = useState(() => safeGet("theme", "light"));
  const [online, setOnline] = useState(false);
  const [authUser, setAuthUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [docs, setDocs] = useState([]);
  const [activity, setActivity] = useState([]);
  const endRef = useRef(null);
  const abortRef = useRef(null);

  useEffect(() => {
    const unsubscribe = observeAuthState((user) => {
      setAuthUser(user);
      setAuthLoading(false);
    });

    return () => unsubscribe();
  }, []);

  useEffect(() => {
    abortRef.current?.abort();

    setMessages([]);
    setDocs([]);
    setActivity([]);
    setInput("");
    setBusy(false);
    setView("chat");
  }, [authUser?.uid]);
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    safeSet("theme", theme);
  }, [theme]);

  useEffect(() => {
    let alive = true;
    const ping = () =>
      fetch(`${API_URL}/health`)
        .then((r) => alive && setOnline(r.ok))
        .catch(() => alive && setOnline(false));
    ping();
    const t = setInterval(ping, 15000);
    return () => {
      alive = false;
      clearInterval(t);
    };
  }, []);

  const loadDocs = async () => {
    try {
      const j = await getDocuments();

      setDocs(
        (j.documents ?? []).map((d) => ({
          id: d.file_hash,
          hash: d.file_hash,
          name: d.filename,
          chunks: d.chunks,
          size: d.size ?? 0,
          time: "earlier",
          busy: false,
        })),
      );
    } catch (error) {
      console.error("Could not load documents:", error);
    }
  };

  useEffect(() => {
    if (authUser) {
      loadDocs();
    } else {
      setDocs([]);
    }
  }, [authUser?.uid]);
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages]);

  const send = async (text = input) => {
    const q = text.trim();

    if (!q || busy) return;

    // Collect previous conversation messages
    const conversationHistory = messages
      .filter((m) => !m.pending && !m.error)
      .map((m) => ({
        role: m.role === "ai" ? "assistant" : "user",
        content: m.text,
      }))
      .slice(-10);

    const pid = uid();

    setView("chat");
    setInput("");
    setBusy(true);

    setActivity((a) =>
      [
        {
          id: uid(),
          text: q,
          time: new Date().toLocaleString(),
        },
        ...a,
      ].slice(0, 30),
    );

    setMessages((m) => [
      ...m,
      {
        id: uid(),
        role: "user",
        text: q,
        time: timeNow(),
      },
      {
        id: pid,
        role: "ai",
        pending: true,
      },
    ]);

    const ctrl = new AbortController();
    abortRef.current = ctrl;

    try {
      let r;

      try {
        r = await askAgent(q, conversationHistory, ctrl.signal);

        setOnline(true);
      } catch (e) {
        if (e.name === "AbortError" || e.http) {
          throw e;
        }

        setOnline(false);
        r = await demoAnswer(q);
      }

      setMessages((m) =>
        m.map((x) =>
          x.id === pid
            ? {
                ...x,
                pending: false,
                text: r.answer,
                sources: r.sources,
                time: timeNow(),
              }
            : x,
        ),
      );
    } catch (e) {
      if (e.name !== "AbortError") {
        setMessages((m) =>
          m.map((x) =>
            x.id === pid
              ? {
                  ...x,
                  pending: false,
                  error: true,
                  text: "Something went wrong. Please try again.",
                  time: timeNow(),
                }
              : x,
          ),
        );
      }
    } finally {
      setBusy(false);
    }
  };

  const newChat = () => {
    abortRef.current?.abort();
    setMessages([]);
    setInput("");
    setBusy(false);
    setView("chat");
  };

  const addFiles = async (files) => {
    const pdfs = files.filter((f) => f.name.toLowerCase().endsWith(".pdf"));
    if (pdfs.length < files.length) alert("Only PDF files are supported.");
    if (!pdfs.length) return;
    const entries = pdfs.map((f) => ({
      id: uid(),
      name: f.name,
      size: f.size,
      time: timeNow(),
      busy: true,
      chunks: 0,
      file: f,
    }));
    setDocs((d) => [...entries.map(({ file, ...e }) => e), ...d]);
    for (const e of entries) {
      try {
        await uploadPDF(e.file);
      } catch (err) {
        alert(`${e.name}: ${err.message}`);
        setDocs((d) => d.filter((x) => x.id !== e.id));
        continue;
      }
    }
    loadDocs();
  };

  const removeDoc = async (d) => {
    if (!d.hash || !confirm(`Delete "${d.name}"?`)) return;

    try {
      await deleteDocument(d.hash);

      setDocs((x) => x.filter((y) => y.id !== d.id));
    } catch (error) {
      console.error("Document deletion failed:", error);
      alert("Could not delete the document.");
    }
  };

  const crumb = useMemo(
    () =>
      ({
        chat: "Chat assistant",
        sources: "Knowledge sources",
        activity: "Recent activity",
      })[view],
    [view],
  );
  if (authLoading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "grid",
          placeItems: "center",
          fontFamily: "Arial",
        }}
      >
        Loading Nexus AI...
      </div>
    );
  }

  if (!authUser) {
    return <AuthScreen />;
  }
  return (
    <div className="app">
      <Sidebar
        view={view}
        setView={setView}
        open={navOpen}
        onClose={() => setNavOpen(false)}
        onNew={newChat}
        docCount={docs.length}
        userEmail={authUser?.email}
      />
      {navOpen && <div className="scrim" onClick={() => setNavOpen(false)} />}

      <main className="main">
        <header className="topbar">
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <button
              className="icon-btn menu-btn"
              onClick={() => setNavOpen(true)}
              aria-label="Open menu"
            >
              <Icon.menu />
            </button>
            <div className="crumbs">
              Workspace <span>/</span> <b>{crumb}</b>
            </div>
          </div>
          <div className="top-actions">
            <div
              className="status"
              title={
                online ? "Backend connected" : "Backend offline — demo mode"
              }
            >
              <i className={`dot ${online ? "" : "off"}`} />
              <span>{online ? "API Connected" : "Demo mode"}</span>
            </div>
            <button
              className="icon-btn"
              onClick={() => setTheme(theme === "light" ? "dark" : "light")}
              aria-label="Toggle theme"
            >
              {theme === "light" ? <Icon.moon /> : <Icon.sun />}
            </button>
            <button
              className="icon-btn"
              onClick={async () => {
                try {
                  await logoutUser();
                } catch (error) {
                  alert("Could not log out: " + error.message);
                }
              }}
            >
              Sign Out
            </button>
          </div>
        </header>

        {view === "chat" && (
          <>
            <div className="scroll">
              {messages.length === 0 ? (
                <Welcome onPick={send} />
              ) : (
                <div className="thread">
                  {messages.map((m) => (
                    <Message key={m.id} m={m} />
                  ))}
                  <div ref={endRef} />
                </div>
              )}
            </div>
            <Composer
              value={input}
              setValue={setInput}
              onSend={() => send()}
              busy={busy}
              onAttach={() => setView("sources")}
            />
          </>
        )}
        {view === "sources" && (
          <div className="scroll">
            <Sources docs={docs} onFiles={addFiles} onDelete={removeDoc} />
          </div>
        )}
        {view === "activity" && (
          <div className="scroll">
            <Activity items={activity} onOpen={send} />
          </div>
        )}
        {view === "settings" && (
          <div className="scroll">
            <SettingsPage
              user={authUser}
              theme={theme}
              setTheme={setTheme}
              onLogout={logoutUser}
            />
          </div>
        )}
        {view === "help" && (
          <div className="scroll">
            <HelpPage user={authUser} />
          </div>
        )}
      </main>
    </div>
  );
}
