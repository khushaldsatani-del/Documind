import { useEffect, useMemo, useState } from "react";
import { Bot, Copy, Send, Users } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import api from "../../../api/api";

export default function MultiDocumentPage({ documents = [] }) {
  const [selectedIds, setSelectedIds] = useState([]);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const selectedDocuments = useMemo(() => {
    return documents.filter((doc) => selectedIds.includes(doc.id));
  }, [documents, selectedIds]);

  function toggleDocument(documentId) {
    setSelectedIds((prev) =>
      prev.includes(documentId)
        ? prev.filter((id) => id !== documentId)
        : [...prev, documentId]
    );
  }

  async function askMultiDocument() {
    if (!question.trim()) return;

    if (selectedIds.length < 2) {
      alert("Please select at least two documents for multi-document chat.");
      return;
    }

    const userMessage = {
      role: "user",
      content: question,
    };

    setMessages((prev) => [...prev, userMessage]);
    setQuestion("");
    setLoading(true);

    try {
      const response = await api.post("/chat/multi-document", {
        question,
        document_ids: selectedIds,
        session_id: null,
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: response.data.answer,
          sources: response.data.sources || [],
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            error.response?.data?.detail ||
            "Failed to compare selected documents.",
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function copyAnswer(text) {
    navigator.clipboard.writeText(text);
  }

  useEffect(() => {
    setSelectedIds([]);
    setMessages([]);
    setQuestion("");
  }, [documents.length]);

  return (
    <div className="multidoc-page">
      <div className="multidoc-sidebar">
        <div className="multidoc-title">
          <Users size={18} />
          Multi-Document Chat
        </div>

        <p className="multidoc-subtitle">
          Select at least two documents and ask one question across them.
        </p>

        <div className="multidoc-doc-list">
          {documents.map((doc) => (
            <button
              key={doc.id}
              className={`multidoc-doc ${
                selectedIds.includes(doc.id) ? "active" : ""
              }`}
              onClick={() => toggleDocument(doc.id)}
            >
              <span>{doc.title}</span>
              <small>{doc.file_type?.toUpperCase()}</small>
            </button>
          ))}
        </div>

        <div className="selected-count">
          {selectedIds.length} document{selectedIds.length === 1 ? "" : "s"} selected
        </div>
      </div>

      <div className="multidoc-chat chat-area">
        <div className="chat-scroll">
          {messages.length === 0 && (
            <div className="assistant-message-row">
              <div className="assistant-avatar">
                <Bot size={18} />
              </div>

              <div className="assistant-message">
                <p>
                  Select multiple documents and ask a comparison question.
                </p>

                <p>
                  Example: <b>Compare sales performance between these reports.</b>
                </p>
              </div>
            </div>
          )}

          {messages.map((message, index) =>
            message.role === "user" ? (
              <div className="user-message-row" key={index}>
                <div className="user-message">{message.content}</div>
              </div>
            ) : (
              <div className="assistant-message-row" key={index}>
                <div className="assistant-avatar">
                  <Bot size={18} />
                </div>

                <div className="assistant-message summary-result-message">
                  <div className="markdown-body">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {message.content}
                    </ReactMarkdown>
                  </div>

                  {message.sources?.length > 0 && (
                    <div className="sources-box">
                      <div className="sources-toggle">Sources</div>

                      {message.sources.map((source, sourceIndex) => (
                        <div className="source-chip" key={sourceIndex}>
                          <b>{source.document_title}</b>
                        </div>
                      ))}
                    </div>
                  )}

                  <div className="summary-bottom-actions">
                    <button onClick={() => copyAnswer(message.content)}>
                      <Copy size={15} />
                      Copy
                    </button>
                  </div>
                </div>
              </div>
            )
          )}

          {loading && (
            <div className="assistant-message-row">
              <div className="assistant-avatar">
                <Bot size={18} />
              </div>

              <div className="assistant-message">
                <p>Comparing selected documents...</p>
              </div>
            </div>
          )}
        </div>

        <div className="chat-input">
          <div className="chat-input-flat">
            <input
              placeholder="Ask across selected documents..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  askMultiDocument();
                }
              }}
            />

            <button className="send-btn" onClick={askMultiDocument}>
              <Send size={16} />
            </button>
          </div>

          <p className="disclaimer">
            Multi-document answers compare only the selected documents.
          </p>
        </div>
      </div>
    </div>
  );
}