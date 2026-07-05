import { useEffect, useState } from "react";
import {
    ChevronDown,
    Bot,
    Copy,
    ThumbsUp,
    ThumbsDown,
    Bookmark,
    Paperclip,
    Send,

} from "lucide-react";
import api from "../../api/api";
import SummaryPage from "./summary/SummaryPage";
import KeyPointsPage from "./keypoints/KeyPointsPage";
import AnalyticsPage from "./analytics/AnalyticsPage";
import MultiDocumentPage from "./multidoc/MultiDocumentPage";
import QuizPage from "./quiz/QuizPage";
import ExportChatPage from "./export/ExportChatPage";

function formatAnswer(text = "") {
    let formatted = text;

    formatted = formatted.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
    formatted = formatted.replace(/\n/g, "<br />");

    return formatted;
}

export default function MainWorkspace({
    activeTool,
    activeDocument,
    activeSessionId,
    setActiveSessionId,
    onChatCreated,
    documents = [],
}) {
    const [question, setQuestion] = useState("");
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);

    async function loadSessionMessages(sessionId) {
        if (!sessionId) {
            setMessages([]);
            return;
        }

        try {
            const response = await api.get(`/chat/sessions/${sessionId}/messages`);

            const formattedMessages = response.data.map((message) => ({
                role: message.role,
                content: message.content,
                sources: [],
                citations: [],
                chart_url: null,
            }));

            setMessages(formattedMessages);
        } catch {
            setMessages([]);
        }
    }

    useEffect(() => {
        setQuestion("");

        if (activeSessionId) {
            loadSessionMessages(activeSessionId);
        } else {
            setMessages([]);
        }
    }, [activeDocument?.id, activeSessionId]);

    async function sendQuestion(customQuestion = null) {
        const finalQuestion = customQuestion || question;

        if (!finalQuestion.trim() || !activeDocument) return;

        setMessages((prev) => [
            ...prev,
            {
                role: "user",
                content: finalQuestion,
            },
        ]);

        setQuestion("");
        setLoading(true);

        try {
            const response = await api.post("/chat/document", {
                question: finalQuestion,
                document_id: activeDocument.id,
                document_ids: null,
                session_id: activeSessionId || null,
            });

            if (response.data.session_id) {
                setActiveSessionId(response.data.session_id);

                if (onChatCreated) {
                    await onChatCreated(response.data.session_id);
                }
            }

            setMessages((prev) => [
                ...prev,
                {
                    role: "assistant",
                    content: response.data.answer,
                    sources: response.data.sources || [],
                    citations: response.data.citations || [],
                    chart_url: response.data.chart_url || null,
                },
            ]);
        } catch (error) {
            setMessages((prev) => [
                ...prev,
                {
                    role: "assistant",
                    content:
                        error.response?.data?.detail ||
                        "Something went wrong while asking the document.",
                },
            ]);
        } finally {
            setLoading(false);
        }
    }

    function startNewChat() {
        setActiveSessionId(null);
        setMessages([]);
        setQuestion("");
    }

    async function generateToolResult(tool) {
        if (tool === "summary") {
            await sendQuestion(
                "Summarize this document in English in a clean professional format."
            );
        }

        if (tool === "keypoints") {
            await sendQuestion(
                "Extract the key points from this document in English using bullet points."
            );
        }

        if (tool === "quiz") {
            await sendQuestion(
                "Create a quiz from this document in English. Use numbered questions with options A, B, C, D and include the correct answer after each question."
            );
        }
    }

    if (!activeDocument) {
        return (
            <main className="main-workspace empty-state">
                <h1>Select a document</h1>
                <p>Choose a document from the left sidebar to start working.</p>
            </main>
        );
    }

    return (
        <main className="main-workspace">
            <div className="top-bar">
                <div className="top-bar-title">
                    {activeDocument.title}
                    <ChevronDown size={16} />
                </div>

                <button className="new-chat-btn" onClick={startNewChat}>
                    New Chat
                </button>
            </div>

            <div className="workspace-body">
                {activeTool === "chat" && (
                    <div className="chat-area">
                        <div className="chat-scroll">
                            {messages.length === 0 && (
                                <div className="assistant-message-row">
                                    <div className="assistant-avatar">
                                        <Bot size={18} />
                                    </div>

                                    <div>
                                        <div className="assistant-message">
                                            <p>
                                                Ask anything about <b>{activeDocument.title}</b>.
                                            </p>
                                        </div>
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

                                        <div>
                                            <div className="assistant-message">
                                                <div
                                                    className="formatted-answer"
                                                    dangerouslySetInnerHTML={{
                                                        __html: formatAnswer(message.content),
                                                    }}
                                                />

                                                {message.chart_url && (
                                                    <img
                                                        src={`http://127.0.0.1:8000${message.chart_url}`}
                                                        alt="Generated chart"
                                                        style={{
                                                            width: "100%",
                                                            marginTop: "14px",
                                                            borderRadius: "12px",
                                                        }}
                                                    />
                                                )}

                                                {message.sources?.length > 0 && (
                                                    <div className="sources-box">
                                                        <div className="sources-toggle">
                                                            Sources
                                                            <ChevronDown size={14} />
                                                        </div>

                                                        {message.sources.map((source, sourceIndex) => (
                                                            <div className="source-chip" key={sourceIndex}>
                                                                Page {source.page_number ?? "-"}{" "}
                                                                <b>{source.document_title}</b>
                                                            </div>
                                                        ))}
                                                    </div>
                                                )}

                                                <div className="message-actions">
                                                    <button>
                                                        <Copy size={15} />
                                                    </button>
                                                    <button>
                                                        <ThumbsUp size={15} />
                                                    </button>
                                                    <button>
                                                        <ThumbsDown size={15} />
                                                    </button>
                                                    <button>
                                                        <Bookmark size={15} />
                                                    </button>
                                                </div>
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
                                        <p>Thinking...</p>
                                    </div>
                                </div>
                            )}
                        </div>



                        <div className="chat-input">
                            <div className="chat-input-flat">
                                <button className="attach-btn">
                                    <Paperclip size={17} />
                                </button>

                                <input
                                    placeholder="Ask anything about this document..."
                                    value={question}
                                    onChange={(e) => setQuestion(e.target.value)}
                                    onKeyDown={(e) => {
                                        if (e.key === "Enter") {
                                            sendQuestion();
                                        }
                                    }}
                                />

                                <button className="send-btn" onClick={() => sendQuestion()}>
                                    <Send size={16} />
                                </button>
                            </div>

                            <p className="disclaimer">
                                AI can make mistakes. Consider checking important information.
                            </p>
                        </div>
                    </div>
                )}

                {activeTool === "summary" && (
                    <SummaryPage activeDocument={activeDocument} />
                )}

                {activeTool === "keypoints" && (
                    <KeyPointsPage activeDocument={activeDocument} />
                )}
                {activeTool === "analytics" && (
                    <AnalyticsPage activeDocument={activeDocument} />
                )}
                {activeTool === "multidoc" && (
                    <MultiDocumentPage documents={documents} />
                )}
                {activeTool === "quiz" && (
                    <QuizPage activeDocument={activeDocument} />
                )}
                {activeTool === "export" && (
                    <ExportChatPage activeSessionId={activeSessionId} />
                )}
            </div>
        </main>
    );
}