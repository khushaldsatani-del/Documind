import { useEffect, useState } from "react";
import { Bot, Copy, RefreshCw, HelpCircle } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import api from "../../../api/api";

export default function QuizPage({ activeDocument }) {
  const [quiz, setQuiz] = useState("");
  const [loading, setLoading] = useState(false);

  async function generateQuiz() {
    if (!activeDocument?.id) return;

    setLoading(true);

    try {
      const response = await api.post("/chat/document", {
        question:
          "Create a quiz from this document in English. Generate 10 multiple-choice questions. Each question must have options A, B, C, D. After each question, show the correct answer and a short explanation. Use clean Markdown formatting.",
        document_id: activeDocument.id,
        document_ids: null,
        session_id: null,
      });

      setQuiz(response.data.answer);
    } catch (error) {
      setQuiz(error.response?.data?.detail || "Failed to generate quiz.");
    } finally {
      setLoading(false);
    }
  }

  function copyQuiz() {
    navigator.clipboard.writeText(quiz);
  }

  useEffect(() => {
    setQuiz("");
  }, [activeDocument?.id]);

  return (
    <div className="tool-page chat-area">
      <div className="chat-scroll">
        {!quiz && !loading && (
          <div className="assistant-message-row">
            <div className="assistant-avatar">
              <Bot size={18} />
            </div>

            <div className="assistant-message">
              <p>
                Click <b>Generate Quiz</b> to create multiple-choice questions
                from <b>{activeDocument?.title}</b>.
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
              <p>Generating quiz...</p>
            </div>
          </div>
        )}

        {quiz && !loading && (
          <div className="assistant-message-row">
            <div className="assistant-avatar">
              <HelpCircle size={18} />
            </div>

            <div className="assistant-message summary-result-message">
              <div className="markdown-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {quiz}
                </ReactMarkdown>
              </div>

              <div className="summary-bottom-actions">
                <button onClick={generateQuiz} disabled={loading}>
                  <RefreshCw size={15} />
                  Regenerate Quiz
                </button>

                <button onClick={copyQuiz}>
                  <Copy size={15} />
                  Copy
                </button>
              </div>
            </div>
          </div>
        )}
      </div>

      {!quiz && !loading && (
        <div className="summary-bottom-actions summary-start-actions">
          <button onClick={generateQuiz}>
            <RefreshCw size={15} />
            Generate Quiz
          </button>
        </div>
      )}
    </div>
  );
}