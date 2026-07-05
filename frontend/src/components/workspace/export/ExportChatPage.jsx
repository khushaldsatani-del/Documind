import { Download, FileText, FileCode, FileType, Bot } from "lucide-react";
import api from "../../../api/api";

const exportOptions = [
  { format: "pdf", label: "PDF", icon: FileText },
  { format: "docx", label: "DOCX", icon: FileType },
  { format: "md", label: "Markdown", icon: FileCode },
  { format: "txt", label: "TXT", icon: FileText },
];

export default function ExportChatPage({ activeSessionId }) {
  async function exportChat(format) {
    if (!activeSessionId) {
      alert("Please open or create a chat session first.");
      return;
    }

    try {
      const response = await api.post(
        "/exports/chat",
        {
          session_id: activeSessionId,
          format,
        },
        {
          responseType: "blob",
        }
      );

      const blobUrl = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");

      link.href = blobUrl;
      link.download = `documind_chat_export.${format}`;
      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(blobUrl);
    } catch (error) {
      alert(error.response?.data?.detail || "Export failed.");
    }
  }

  return (
    <div className="tool-page chat-area">
      <div className="chat-scroll">
        <div className="assistant-message-row">
          <div className="assistant-avatar">
            <Bot size={18} />
          </div>

          <div className="assistant-message export-message">
            <h2>Export Chat</h2>
            <p>
              Download the current chat conversation in your preferred format.
            </p>

            <div className="export-grid">
              {exportOptions.map((option) => {
                const Icon = option.icon;

                return (
                  <button
                    key={option.format}
                    className="export-option-card"
                    onClick={() => exportChat(option.format)}
                  >
                    <Icon size={22} />
                    <span>{option.label}</span>
                    <small>Download .{option.format}</small>
                  </button>
                );
              })}
            </div>

            {!activeSessionId && (
              <p className="export-warning">
                No active chat selected. Ask a question first or open a chat
                from history.
              </p>
            )}

           
          </div>
        </div>
      </div>
    </div>
  );
}