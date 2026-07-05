import { useEffect, useState } from "react";
import { Bot, Copy, RefreshCw } from "lucide-react";
import api from "../../../api/api";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";



function formatAnswer(text = "") {
    return text
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/\n/g, "<br />");
}

export default function SummaryPage({ activeDocument }) {
    const [summary, setSummary] = useState("");
    const [loading, setLoading] = useState(false);

    async function generateSummary() {
        if (!activeDocument?.id) return;

        setLoading(true);

        try {
            const response = await api.post("/chat/document", {
                question:
                    "Summarize this document in English in a clean professional format. Include Executive Summary, Important Details, Key Takeaways, and Final Conclusion.",
                document_id: activeDocument.id,
                document_ids: null,
                session_id: null,
            });

            setSummary(response.data.answer);
        } catch (error) {
            setSummary(error.response?.data?.detail || "Failed to generate summary.");
        } finally {
            setLoading(false);
        }
    }

    function copySummary() {
        navigator.clipboard.writeText(summary);
    }

    useEffect(() => {
        setSummary("");
    }, [activeDocument?.id]);

    return (
        <div className="summary-page chat-area">
            <div className="chat-scroll">
                {!summary && !loading && (
                    <div className="assistant-message-row">
                        <div className="assistant-avatar">
                            <Bot size={18} />
                        </div>

                        <div className="assistant-message">
                            <p>
                                Click <b>Generate Summary</b> to create a clean summary for{" "}
                                <b>{activeDocument?.title}</b>.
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
                            <p>Generating professional summary...</p>
                        </div>
                    </div>
                )}

                {summary && !loading && (
                    <div className="assistant-message-row">
                        <div className="assistant-avatar">
                            <Bot size={18} />
                        </div>

                        <div className="assistant-message summary-result-message">
                            <div className="formatted-answer markdown-body">
                                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                                    {summary}
                                </ReactMarkdown>
                            </div>

                            <div className="summary-bottom-actions">
                                <button onClick={generateSummary} disabled={loading}>
                                    <RefreshCw size={15} />
                                    Regenerate Summary
                                </button>

                                <button onClick={copySummary}>
                                    <Copy size={15} />
                                    Copy
                                </button>
                            </div>
                        </div>
                    </div>
                )}
            </div>

            {!summary && !loading && (
                <div className="summary-bottom-actions summary-start-actions">
                    <button onClick={generateSummary}>
                        <RefreshCw size={15} />
                        Generate Summary
                    </button>
                </div>
            )}
        </div>
    );
}