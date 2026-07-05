import { useEffect, useState } from "react";
import { Bot, Copy, RefreshCw } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import api from "../../../api/api";

export default function KeyPointsPage({ activeDocument }) {
  const [keyPoints, setKeyPoints] = useState("");
  const [loading, setLoading] = useState(false);

  async function generateKeyPoints() {
    if (!activeDocument?.id) return;

    setLoading(true);

    try {
      const response = await api.post("/chat/document", {
        question:
          "Extract the key points from this document in English. Use clear headings, bullet points, important numbers, names, dates, trends, and final key conclusions.",
        document_id: activeDocument.id,
        document_ids: null,
        session_id: null,
      });

      setKeyPoints(response.data.answer);
    } catch (error) {
      setKeyPoints(error.response?.data?.detail || "Failed to generate key points.");
    } finally {
      setLoading(false);
    }
  }

  function copyKeyPoints() {
    navigator.clipboard.writeText(keyPoints);
  }

  useEffect(() => {
    setKeyPoints("");
  }, [activeDocument?.id]);

  return (
    <div className="tool-page chat-area">
      <div className="chat-scroll">
        {!keyPoints && !loading && (
          <div className="assistant-message-row">
            <div className="assistant-avatar">
              <Bot size={18} />
            </div>

            <div className="assistant-message">
              <p>
                Click <b>Generate Key Points</b> to extract the most important
                information from <b>{activeDocument?.title}</b>.
              </p>
            </div>
          </div>
        )}

        {loading && (
          <div className="assistant-message-row">
            <div className="assistant-avatar">
              <Bot size={18} />
            </div>

            <div className="assistant-message">
              <p>Extracting key points...</p>
            </div>
          </div>
        )}

        {keyPoints && !loading && (
          <div className="assistant-message-row">
            <div className="assistant-avatar">
              <Bot size={18} />
            </div>

            <div className="assistant-message summary-result-message">
              <div className="markdown-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {keyPoints}
                </ReactMarkdown>
              </div>

              <div className="summary-bottom-actions">
                <button onClick={generateKeyPoints} disabled={loading}>
                  <RefreshCw size={15} />
                  Regenerate Key Points
                </button>

                <button onClick={copyKeyPoints}>
                  <Copy size={15} />
                  Copy
                </button>
              </div>
            </div>
          </div>
        )}
      </div>

      {!keyPoints && !loading && (
        <div className="summary-bottom-actions summary-start-actions">
          <button onClick={generateKeyPoints}>
            <RefreshCw size={15} />
            Generate Key Points
          </button>
        </div>
      )}
    </div>
  );
}