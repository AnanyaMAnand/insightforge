import { useEffect, useRef, useState, type FormEvent } from "react";
import { Bot, FileText, MessageSquare, Send, Sparkles, Table as TableIcon, User, UploadCloud } from "lucide-react";
import { useCurrentDataset } from "../hooks/useDataset";
import { getExplorerData } from "../services/analysis";
import { uploadDocument } from "../services/documents";
import type { Dataset } from "../types/dataset";

interface ChatTableRow {
  label: string;
  value: string | number;
}

interface ChatResult {
  answer: string;
  target_metric?: string;
  target_dimension?: string;
  chart_type?: string;
  table?: ChatTableRow[];
  supporting_data?: string;
}

interface Citation {
  chunk_id: string;
  text: string;
  score: number;
}

interface Message {
  id: string;
  sender: "user" | "agent";
  text: string;
  timestamp: string;
  data?: ChatResult;
  citations?: Citation[];
  error?: boolean;
}

interface DatasetColumn {
  name: string;
  dtype: string;
}

const now = () => new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
const createId = () => globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`;

function assistantGreeting(filename: string, rows: number) {
  return `I’m ready to answer questions about ${filename}. The analysis is calculated from its ${rows.toLocaleString()} uploaded records. Ask about totals, averages, trends, categories, or data quality.`;
}

export default function AnalystChat() {
  const datasets = useCurrentDataset();
  const dataset = datasets.dataset;
  if (datasets.isLoading) {
    return <div className="chat-state"><span className="chat-state__loader" /> Loading your workspace…</div>;
  }
  if (datasets.isError) {
    return <div className="chat-state chat-state--error">Your datasets could not be loaded: {datasets.error.message}</div>;
  }
  return (
    <AnalystChatWorkspace
      key={dataset?.id ?? "no-dataset"}
      dataset={dataset}
    />
  );
}

function AnalystChatWorkspace({ dataset }: { dataset?: Dataset }) {
  const datasetId = dataset?.id;
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const documentInput = useRef<HTMLInputElement>(null);
  const [columns, setColumns] = useState<DatasetColumn[]>([]);
  const [messages, setMessages] = useState<Message[]>(() => dataset ? [{
    id: createId(),
    sender: "agent",
    text: assistantGreeting(dataset.filename ?? dataset.name ?? "this dataset", dataset.row_count ?? 0),
    timestamp: now(),
  }] : []);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [documentStatus, setDocumentStatus] = useState("");

  useEffect(() => {
    if (!datasetId) return;
    let active = true;
    getExplorerData(datasetId, "cleaned", 1, 1)
      .then(result => {
        if (active) setColumns(result.columns ?? []);
      })
      .catch(() => {
        if (active) setColumns([]);
      });
    return () => {
      active = false;
    };
  }, [datasetId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const numericColumn = columns.find(column => /^(int|float|number|decimal)/i.test(column.dtype));
  const dimensionColumn = columns.find(column => !/^(int|float|number|decimal|datetime|bool)/i.test(column.dtype));
  const suggestions = [
    "Summarize this dataset",
    ...(numericColumn ? [`What is the average ${numericColumn.name}?`] : []),
    ...(numericColumn && dimensionColumn
      ? [`Which ${dimensionColumn.name} has the highest ${numericColumn.name}?`]
      : []),
    "Check this dataset for missing values",
  ];

  const uploadReference = async (file: File | undefined) => {
    if (!file || !datasetId) return;
    setDocumentStatus("Indexing reference…");
    try {
      const result = await uploadDocument(datasetId, file);
      setDocumentStatus(`${result.filename} added as a reference (${result.chunk_count} sections).`);
    } catch (cause) {
      setDocumentStatus(cause instanceof Error ? cause.message : "The reference document could not be indexed.");
    } finally {
      if (documentInput.current) documentInput.current.value = "";
    }
  };

  const handleSend = async (event?: FormEvent) => {
    event?.preventDefault();
    const userText = input.trim();
    if (!datasetId || !userText || loading) return;

    const userMessage: Message = {
      id: createId(),
      sender: "user",
      text: userText,
      timestamp: now(),
    };
    const assistantId = createId();
    setMessages(previous => [...previous, userMessage, {
      id: assistantId,
      sender: "agent",
      text: "",
      timestamp: now(),
    }]);
    setInput("");
    setLoading(true);

    try {
      const apiBase = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");
      const response = await fetch(`${apiBase}/api/v1/datasets/${datasetId}/chat/stream`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        credentials: "include",
        body: JSON.stringify({ query: userText }),
      });

      if (!response.ok) {
        const body = await response.text();
        let detail = body;
        try {
          detail = JSON.parse(body).detail ?? body;
        } catch {
          // Keep the plain response text when the server does not return JSON.
        }
        throw new Error(typeof detail === "string" ? detail : "The question could not be answered.");
      }
      if (!response.body) throw new Error("The server did not return a response stream.");

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let answer = "";
      let result: ChatResult | undefined;
      let citations: Citation[] = [];

      const processBlock = (block: string) => {
        const data = block.split(/\r?\n/).find(line => line.startsWith("data: "));
        if (!data) return;
        const event = JSON.parse(data.slice(6));
        if (event.type === "delta") {
          answer += event.text;
          setMessages(previous => previous.map(message =>
            message.id === assistantId ? { ...message, text: answer } : message
          ));
        } else if (event.type === "done") {
          result = event.result;
          citations = event.citations ?? [];
        } else if (event.type === "error") {
          throw new Error(event.message ?? "The analyst could not answer this question.");
        }
      };

      while (true) {
        const { done, value } = await reader.read();
        buffer += decoder.decode(value ?? new Uint8Array(), { stream: !done });
        const blocks = buffer.split(/\r?\n\r?\n/);
        buffer = blocks.pop() ?? "";
        blocks.forEach(processBlock);
        if (done) break;
      }
      if (buffer.trim()) processBlock(buffer);
      if (!result) throw new Error("The response ended before the analysis was complete. Please try again.");

      setMessages(previous => previous.map(message =>
        message.id === assistantId
          ? { ...message, text: answer || result?.answer || "No answer was produced.", data: result, citations }
          : message
      ));
    } catch (cause) {
      const errorText = cause instanceof Error ? cause.message : "The analysis request failed.";
      setMessages(previous => previous.map(message =>
        message.id === assistantId
          ? { ...message, text: errorText, error: true }
          : message
      ));
    } finally {
      setLoading(false);
    }
  };

  if (!dataset) {
    return (
      <div className="chat-empty">
        <div className="chat-empty__icon"><MessageSquare size={24} /></div>
        <span className="chat-eyebrow">DATA ANALYST</span>
        <h1>Start with your own data</h1>
        <p>Upload a CSV, Excel, TSV, or JSON file to ask questions grounded in your records. Example datasets are not loaded automatically.</p>
        <button
          className="chat-primary-button"
          onClick={() => window.dispatchEvent(new Event("insightforge:open-upload"))}
        >
          <UploadCloud size={17} /> Upload a dataset
        </button>
      </div>
    );
  }

  return (
    <div className="analyst-chat-page">
      <section className="analyst-chat" aria-label="Dataset analyst chat">
        <header className="analyst-chat__header">
          <div className="analyst-chat__identity">
            <div className="analyst-chat__avatar"><Bot size={19} /></div>
            <div>
              <strong>InsightForge Analyst</strong>
              <span><i /> Connected to {dataset.filename ?? dataset.name}</span>
            </div>
          </div>
          <div className="analyst-chat__dataset">
            <span>{(dataset.row_count ?? 0).toLocaleString()} rows</span>
            <span>{dataset.column_count ?? columns.length} columns</span>
            <span className="analyst-chat__grounded"><Sparkles size={13} /> Data grounded</span>
          </div>
        </header>

        <div className="analyst-chat__body">
          {messages.length === 1 && (
            <div className="chat-suggestions">
              <span>Try a question</span>
              <div>
                {suggestions.map(question => (
                  <button key={question} onClick={() => setInput(question)} disabled={loading}>
                    {question}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="chat-messages" aria-live="polite">
            {messages.map(message => (
              <article
                key={message.id}
                className={`chat-message chat-message--${message.sender}${message.error ? " chat-message--error" : ""}`}
              >
                <div className="chat-message__avatar">
                  {message.sender === "agent" ? <Bot size={16} /> : <User size={16} />}
                </div>
                <div className="chat-message__content">
                  <div className="chat-message__meta">
                    <strong>{message.sender === "agent" ? "Analyst" : "You"}</strong>
                    <time>{message.timestamp}</time>
                  </div>
                  <p>{message.text || (loading ? "Calculating from your uploaded records…" : "")}</p>
                  {message.data?.table?.length ? (
                    <div className="chat-result-table">
                      <div className="chat-result-table__title"><TableIcon size={14} /> Supporting results</div>
                      {message.data.table.map((row, index) => (
                        <div className="chat-result-table__row" key={`${row.label}-${index}`}>
                          <span>{row.label}</span>
                          <strong>{typeof row.value === "number" ? row.value.toLocaleString(undefined, { maximumFractionDigits: 2 }) : row.value}</strong>
                        </div>
                      ))}
                    </div>
                  ) : null}
                  {message.data?.supporting_data && <small className="chat-message__evidence">{message.data.supporting_data}</small>}
                  {message.citations?.length ? (
                    <details className="chat-citations">
                      <summary><FileText size={13} /> {message.citations.length} reference passages</summary>
                      {message.citations.slice(0, 3).map(citation => (
                        <blockquote key={citation.chunk_id}>{citation.text}</blockquote>
                      ))}
                    </details>
                  ) : null}
                </div>
              </article>
            ))}
            <div ref={messagesEndRef} />
          </div>

          {documentStatus && <div className="chat-document-status" role="status">{documentStatus}</div>}
        </div>

        <footer className="analyst-chat__footer">
          <div className="chat-reference-action">
            <button type="button" onClick={() => documentInput.current?.click()} disabled={loading}>
              <FileText size={15} /> Add reference document
            </button>
            <input
              ref={documentInput}
              type="file"
              accept=".pdf,.txt,.md,.csv,.tsv"
              className="visually-hidden"
              onChange={event => void uploadReference(event.target.files?.[0])}
            />
            <span>PDF, TXT, MD, CSV or TSV</span>
          </div>
          <form className="chat-composer" onSubmit={event => void handleSend(event)}>
            <textarea
              value={input}
              onChange={event => setInput(event.target.value)}
              onKeyDown={event => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  void handleSend();
                }
              }}
              maxLength={2000}
              rows={2}
              placeholder="Ask a question about this dataset…"
              aria-label="Question about this dataset"
              disabled={loading}
            />
            <button
              type="submit"
              className="chat-send-button"
              disabled={loading || !input.trim()}
              aria-label="Send question"
            >
              <Send size={17} />
            </button>
          </form>
          <div className="chat-composer__hint">Enter to send · Shift + Enter for a new line</div>
        </footer>
      </section>
    </div>
  );
}
