import { useRef, useState } from "react";
import {
  FileText,
  MessageSquare,
  Upload,
  Sparkles,
  BarChart3,
  Users,
  Lightbulb,
  Layers,
  HelpCircle,
  Download,
  Search,
  ChevronRight,
  ChevronDown,
  MoreVertical,
} from "lucide-react";
import { useAuth } from "../../context/AuthContext";

const tools = [
  { id: "chat", label: "AI Chat", icon: MessageSquare },
  { id: "summary", label: "Summary", icon: FileText },
  { id: "keypoints", label: "Key Points", icon: Sparkles },
  { id: "analytics", label: "Analytics & Charts", icon: BarChart3 },
  { id: "multidoc", label: "Multi-Document Chat", icon: Users },
  // { id: "insights", label: "Insights", icon: Lightbulb },
  // { id: "flashcards", label: "Flashcards", icon: Layers },
  { id: "quiz", label: "Quiz Generator", icon: HelpCircle },
  { id: "export", label: "Export Chat", icon: Download },
];

const docIconMap = {
  pdf: { className: "doc-icon-pdf", label: "PDF" },
  docx: { className: "doc-icon-docx", label: "DOC" },
  doc: { className: "doc-icon-docx", label: "DOC" },
  csv: { className: "doc-icon-ipynb", label: "CSV" },
  xlsx: { className: "doc-icon-ipynb", label: "XLS" },
  xls: { className: "doc-icon-ipynb", label: "XLS" },
  txt: { className: "doc-icon-docx", label: "TXT" },
  ipynb: { className: "doc-icon-ipynb", label: "IPY" },
};

function DocIcon({ type }) {
  const meta = docIconMap[type] || docIconMap.pdf;
  return <div className={`doc-item-icon ${meta.className}`}>{meta.label}</div>;
}

export default function Sidebar({
  activeTool,
  setActiveTool,
  activeDocument,
  setActiveDocument,
  documents = [],
  chatHistory = [],
  onUploadDocument,
  onOpenDocumentsModal,
  onOpenHistoryModal,
}) {
  const { user, logout } = useAuth();
  const fileInputRef = useRef(null);
  const [search, setSearch] = useState("");

  const filteredDocuments = documents
    .filter((doc) =>
      doc.title?.toLowerCase().includes(search.toLowerCase())
    )
    .slice(0, 5);

  const lastFiveChats = chatHistory.slice(0, 5);

  function handleUploadClick() {
    fileInputRef.current?.click();
  }

  function handleFileChange(e) {
    const file = e.target.files?.[0];

    if (file && onUploadDocument) {
      onUploadDocument(file);
    }

    e.target.value = "";
  }

  function handleLogout() {
    logout();
    window.location.href = "/login";
  }

  return (
    <aside className="sidebar">
      <div className="brand-small">
        <div className="brand-small-icon">
          <FileText size={18} />
        </div>
        <div className="brand-small-text">
          <b>DocuMind AI</b>
          <span>AI Document Reader</span>
        </div>
      </div>

      <button className="upload-btn" onClick={handleUploadClick}>
        <Upload size={16} />
        Upload Document
      </button>

      <input
        type="file"
        ref={fileInputRef}
        style={{ display: "none" }}
        accept=".pdf,.docx,.doc,.csv,.xlsx,.xls,.ipynb,.txt"
        onChange={handleFileChange}
      />

      <div className="sidebar-scroll">
        <div className="sidebar-section">
          <div className="section-title">Documents</div>

          <div className="search-box">
            <Search size={15} />
            <input
              placeholder="Search documents..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          {filteredDocuments.map((doc) => (
            <button
              key={doc.id}
              className={`doc-item ${
                activeDocument?.id === doc.id ? "active" : ""
              }`}
              onClick={() => setActiveDocument(doc)}
            >
              <DocIcon type={doc.file_type} />
              <div className="doc-item-text">
                <b>{doc.title}</b>
                <span>{doc.file_type?.toUpperCase()}</span>
              </div>
              <MoreVertical size={15} className="doc-item-menu" />
            </button>
          ))}

          <button className="view-all-btn" onClick={onOpenDocumentsModal}>
            View all documents
            <ChevronRight size={14} />
          </button>
        </div>

        <div className="sidebar-section">
          <div className="section-title">Tools</div>

          {tools.map((tool) => {
            const Icon = tool.icon;

            return (
              <button
                key={tool.id}
                className={`tool-btn ${activeTool === tool.id ? "active" : ""}`}
                onClick={() => setActiveTool(tool.id)}
              >
                <Icon size={16} />
                {tool.label}
              </button>
            );
          })}
        </div>

        <div className="sidebar-section">
          <div className="section-title">Chat History</div>

          {lastFiveChats.map((item) => (
            <button key={item.id} className="chat-history-flat">
              <MessageSquare size={15} />
              <span>{item.title || "Untitled chat"}</span>
            </button>
          ))}

          <button className="view-all-btn" onClick={onOpenHistoryModal}>
            View all history
            <ChevronRight size={14} />
          </button>
        </div>
      </div>

      <div className="profile-box">
        <div className="avatar">{user?.full_name?.[0] || "U"}</div>
        <div>
          <div className="profile-name">{user?.full_name || "User"}</div>
          <div className="profile-email">{user?.email}</div>
        </div>
        <button className="logout-btn" onClick={handleLogout}>
          <ChevronDown size={16} />
        </button>
      </div>
    </aside>
  );
}