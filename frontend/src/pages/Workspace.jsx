import { useEffect, useState } from "react";
import Sidebar from "../components/workspace/Sidebar";
import MainWorkspace from "../components/workspace/MainWorkspace";
// import RightPanel from "../components/workspace/RightPanel";
import api from "../api/api";
import "../styles/Workspace.css";

export default function Workspace() {
  const [activeTool, setActiveTool] = useState("chat");
  const [activeDocument, setActiveDocument] = useState(null);

  const [documents, setDocuments] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);

  const [uploading, setUploading] = useState(false);
  const [documentsModalOpen, setDocumentsModalOpen] = useState(false);
  const [historyModalOpen, setHistoryModalOpen] = useState(false);

  async function loadDocuments() {
    const response = await api.get("/documents/");
    const sortedDocs = [...response.data].sort((a, b) => b.id - a.id);

    setDocuments(sortedDocs);

    const savedDocumentId = localStorage.getItem("activeDocumentId");

    const savedDocument = sortedDocs.find(
      (doc) => String(doc.id) === String(savedDocumentId)
    );

    setActiveDocument(savedDocument || sortedDocs[0] || null);
  }

  async function loadChatHistory(documentId, openLatest = false) {
    if (!documentId) {
      setChatHistory([]);
      setActiveSessionId(null);
      return;
    }

    const response = await api.get(`/chat/sessions?document_id=${documentId}`);
    const sortedChats = [...response.data].sort((a, b) => b.id - a.id);

    setChatHistory(sortedChats);

    if (openLatest && sortedChats.length > 0) {
      setActiveSessionId(sortedChats[0].id);
    }
  }

  function handleSelectDocument(document) {
    setActiveDocument(document);
    localStorage.setItem("activeDocumentId", document.id);
    setActiveSessionId(null);
    setActiveTool("chat");
    loadChatHistory(document.id, false);
  }

  async function handleChatCreated(sessionId) {
    if (!activeDocument?.id) return;

    setActiveSessionId(sessionId);
    await loadChatHistory(activeDocument.id, false);
  }

  async function handleUploadDocument(file) {
    try {
      setUploading(true);

      const formData = new FormData();
      formData.append("file", file);

      const response = await api.post("/documents/upload", formData);
      const uploadedDocument = response.data;

      setDocuments((prev) => [uploadedDocument, ...prev]);
      setActiveDocument(uploadedDocument);
      localStorage.setItem("activeDocumentId", uploadedDocument.id);
      setActiveTool("chat");
      setActiveSessionId(null);
      setChatHistory([]);
    } catch (error) {
      alert(error.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  async function deleteDocument(documentId) {
    if (!confirm("Delete this document?")) return;

    try {
      await api.delete(`/documents/${documentId}`);

      const updatedDocuments = documents.filter((doc) => doc.id !== documentId);
      setDocuments(updatedDocuments);

      if (activeDocument?.id === documentId) {
        const nextDocument = updatedDocuments[0] || null;
        setActiveDocument(nextDocument);
        setActiveSessionId(null);
        setChatHistory([]);

        if (nextDocument) {
          localStorage.setItem("activeDocumentId", nextDocument.id);
          loadChatHistory(nextDocument.id, false);
        } else {
          localStorage.removeItem("activeDocumentId");
        }
      }
    } catch (error) {
      alert(error.response?.data?.detail || "Delete failed");
    }
  }

  async function deleteAllDocuments() {
    if (!confirm("Delete all documents?")) return;

    for (const doc of documents) {
      await api.delete(`/documents/${doc.id}`);
    }

    setDocuments([]);
    setActiveDocument(null);
    setChatHistory([]);
    setActiveSessionId(null);
    localStorage.removeItem("activeDocumentId");
    setDocumentsModalOpen(false);
  }

  async function deleteChatSession(sessionId) {
    if (!confirm("Delete this chat?")) return;

    await api.delete(`/chat/sessions/${sessionId}`);

    const updatedHistory = chatHistory.filter((chat) => chat.id !== sessionId);
    setChatHistory(updatedHistory);

    if (activeSessionId === sessionId) {
      setActiveSessionId(null);
    }
  }

  async function deleteAllChats() {
    if (!confirm("Delete all chats for this document?")) return;

    for (const chat of chatHistory) {
      await api.delete(`/chat/sessions/${chat.id}`);
    }

    setChatHistory([]);
    setActiveSessionId(null);
    setHistoryModalOpen(false);
  }

  useEffect(() => {
    loadDocuments();
  }, []);

  useEffect(() => {
    if (activeDocument?.id) {
      localStorage.setItem("activeDocumentId", activeDocument.id);
      loadChatHistory(activeDocument.id, false);
    }
  }, [activeDocument?.id]);

  return (
    <div className="workspace-page">
      <Sidebar
        activeTool={activeTool}
        setActiveTool={setActiveTool}
        activeDocument={activeDocument}
        setActiveDocument={handleSelectDocument}
        documents={documents}
        chatHistory={chatHistory}
        activeSessionId={activeSessionId}
        setActiveSessionId={setActiveSessionId}
        onUploadDocument={handleUploadDocument}
        onOpenDocumentsModal={() => setDocumentsModalOpen(true)}
        onOpenHistoryModal={() => setHistoryModalOpen(true)}
      />

      <MainWorkspace
        activeTool={activeTool}
        activeDocument={activeDocument}
        activeSessionId={activeSessionId}
        setActiveSessionId={setActiveSessionId}
        onChatCreated={handleChatCreated}
        documents={documents}
      />

      {/* <RightPanel activeDocument={activeDocument} /> */}

      {uploading && (
        <div className="upload-overlay">
          <div>Uploading and processing document...</div>
        </div>
      )}

      {documentsModalOpen && (
        <div className="modal-backdrop">
          <div className="modal-card">
            <div className="modal-header">
              <h2>All Documents</h2>
              <button onClick={() => setDocumentsModalOpen(false)}>×</button>
            </div>

            <div className="modal-list">
              {documents.map((doc) => (
                <div className="modal-row" key={doc.id}>
                  <div>
                    <b>{doc.title}</b>
                    <span>{doc.file_type?.toUpperCase()}</span>
                  </div>

                  <button
                    className="danger-btn"
                    onClick={() => deleteDocument(doc.id)}
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>

            <button className="delete-all-btn" onClick={deleteAllDocuments}>
              Delete All Documents
            </button>
          </div>
        </div>
      )}

      {historyModalOpen && (
        <div className="modal-backdrop">
          <div className="modal-card">
            <div className="modal-header">
              <h2>Chat History</h2>
              <button onClick={() => setHistoryModalOpen(false)}>×</button>
            </div>

            <div className="modal-list">
              {chatHistory.map((chat) => (
                <div className="modal-row" key={chat.id}>
                  <div>
                    <b>{chat.title}</b>
                    <span>Session #{chat.id}</span>
                  </div>

                  <button
                    className="danger-btn"
                    onClick={() => deleteChatSession(chat.id)}
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>

            <button className="delete-all-btn" onClick={deleteAllChats}>
              Delete All Chats
            </button>
          </div>
        </div>
      )}
    </div>
  );
}