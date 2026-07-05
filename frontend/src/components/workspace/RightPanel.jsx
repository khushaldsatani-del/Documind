import { useEffect, useState } from "react";
import {
  FileText,
  Image as ImageIcon,
  Table,
  Quote,
  Clock,
  ChevronRight,
  Languages,
} from "lucide-react";
import api from "../../api/api";

export default function RightPanel({ activeDocument }) {
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(false);

  async function loadInsights() {
    if (!activeDocument?.id) {
      setInsights(null);
      return;
    }

    try {
      setLoading(true);
      const response = await api.get(`/documents/${activeDocument.id}/insights`);
      setInsights(response.data);
    } catch (error) {
      console.error("Failed to load insights:", error);
      setInsights(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadInsights();
  }, [activeDocument?.id]);

  function formatFileSize(bytes) {
    if (!bytes) return "—";
    const mb = bytes / (1024 * 1024);
    if (mb >= 1) return `${mb.toFixed(2)} MB`;
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  const statistics = insights?.statistics || {};
  const entities = insights?.entities || {};

  const entityCount =
    (entities.emails?.length || 0) +
    (entities.phone_numbers?.length || 0) +
    (entities.urls?.length || 0) +
    (entities.dates?.length || 0) +
    (entities.technologies?.length || 0);

  const topics = entities.technologies?.length
    ? entities.technologies
    : activeDocument?.suggestions?.slice(0, 5) || [];

  return (
    <aside className="right-panel">
      <div className="right-panel-tabs">
        <button className="right-panel-tab active">Overview</button>
      </div>

      {!activeDocument ? (
        <p className="muted">No document selected.</p>
      ) : (
        <>
          <div className="panel-card">
            <div className="doc-info-header">
              <FileText size={16} />
              Document Info
            </div>

            <div className="info-row">
              <span>Pages</span>
              <b>{statistics.pages || "—"}</b>
            </div>

            <div className="info-row">
              <span>Words</span>
              <b>{statistics.words?.toLocaleString() || "—"}</b>
            </div>

            <div className="info-row">
              <span>File Size</span>
              <b>{formatFileSize(activeDocument.file_size)}</b>
            </div>

            <div className="info-row">
              <span>Language</span>
              <b>
                <Languages size={12} style={{ marginRight: 4 }} />
                {insights?.language || "—"}
              </b>
            </div>

            <div className="info-row">
              <span>Uploaded On</span>
              <b>
                {activeDocument.created_at
                  ? new Date(activeDocument.created_at).toLocaleDateString()
                  : "—"}
              </b>
            </div>

            <div className="info-row">
              <span>Reading Time</span>
              <b>
                <Clock size={12} style={{ marginRight: 4 }} />
                {statistics.reading_time || "—"}
              </b>
            </div>
          </div>

          <div className="panel-card">
            <h4>Document Insights</h4>

            {loading ? (
              <p className="muted">Loading insights...</p>
            ) : (
              <>
                <div className="insight-row">
                  <div className="insight-row-left">
                    <ImageIcon size={16} />
                    Entities
                  </div>
                  <span className="insight-count">{entityCount}</span>
                </div>

                <div className="insight-row">
                  <div className="insight-row-left">
                    <Table size={16} />
                    Tables
                  </div>
                  <span className="insight-count">—</span>
                </div>

                <div className="insight-row">
                  <div className="insight-row-left">
                    <ImageIcon size={16} />
                    Images
                  </div>
                  <span className="insight-count">—</span>
                </div>

                <div className="insight-row">
                  <div className="insight-row-left">
                    <Quote size={16} />
                    References
                  </div>
                  <span className="insight-count">
                    {entities.urls?.length || 0}
                  </span>
                </div>

                <div className="topics-label">Top Topics</div>

                <div className="topic-chips">
                  {topics.length > 0 ? (
                    topics.map((topic) => (
                      <span className="topic-chip" key={topic}>
                        {topic}
                      </span>
                    ))
                  ) : (
                    <span className="muted">No topics found</span>
                  )}
                </div>

                <button className="view-insights-link">
                  View all insights
                  <ChevronRight size={14} />
                </button>
              </>
            )}
          </div>
        </>
      )}
    </aside>
  );
}