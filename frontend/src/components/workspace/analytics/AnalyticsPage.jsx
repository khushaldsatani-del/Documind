import { useEffect, useState } from "react";
import { Bot, Copy, RefreshCw, BarChart3 } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import api from "../../../api/api";

const API_BASE_URL = "http://127.0.0.1:8000";

export default function AnalyticsPage({ activeDocument }) {
  const [analysis, setAnalysis] = useState("");
  const [chartUrl, setChartUrl] = useState(null);
  const [loading, setLoading] = useState(false);

  async function generateAnalytics() {
    if (!activeDocument?.id) return;

    setLoading(true);
    setChartUrl(null);

    try {
      const response = await api.post("/chat/document", {
        question:
           "Show Sales trend as a line chart. Use Year on the X-axis and Sales on the Y-axis. Then explain the trend in English.",        document_id: activeDocument.id,
        document_ids: null,
        session_id: null,
      });

      setAnalysis(response.data.answer || "Analytics generated.");

      const finalChartUrl =
        response.data.chart_url ||
        (response.data.chart_path
          ? `/${response.data.chart_path.replaceAll("\\", "/")}`
          : null);

      setChartUrl(finalChartUrl);
    } catch (error) {
      setAnalysis(
        error.response?.data?.detail || "Failed to generate analytics."
      );
      setChartUrl(null);
    } finally {
      setLoading(false);
    }
  }

  function copyAnalysis() {
    navigator.clipboard.writeText(analysis);
  }

  useEffect(() => {
    setAnalysis("");
    setChartUrl(null);
  }, [activeDocument?.id]);

  return (
    <div className="tool-page chat-area">
      <div className="chat-scroll">
        {!analysis && !loading && (
          <div className="assistant-message-row">
            <div className="assistant-avatar">
              <Bot size={18} />
            </div>

            <div className="assistant-message">
              <p>
                Click <b>Generate Analytics</b> to analyze{" "}
                <b>{activeDocument?.title}</b> and create charts if possible.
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
              <p>Generating analytics and charts...</p>
            </div>
          </div>
        )}

        {analysis && !loading && (
          <div className="assistant-message-row">
            <div className="assistant-avatar">
              <BarChart3 size={18} />
            </div>

            <div className="assistant-message summary-result-message">
              <div className="markdown-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {analysis}
                </ReactMarkdown>
              </div>

              {chartUrl && (
                <div className="analytics-chart-box">
                  <img
                    src={`${API_BASE_URL}${chartUrl}`}
                    alt="Generated chart"
                  />
                </div>
              )}

              <div className="summary-bottom-actions">
                <button onClick={generateAnalytics} disabled={loading}>
                  <RefreshCw size={15} />
                  Regenerate Analytics
                </button>

                <button onClick={copyAnalysis}>
                  <Copy size={15} />
                  Copy
                </button>
              </div>
            </div>
          </div>
        )}
      </div>

      {!analysis && !loading && (
        <div className="summary-bottom-actions summary-start-actions">
          <button onClick={generateAnalytics}>
            <RefreshCw size={15} />
            Generate Analytics
          </button>
        </div>
      )}
    </div>
  );
}