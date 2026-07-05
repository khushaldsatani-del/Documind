import { Copy, RefreshCw } from "lucide-react";

export default function SummaryActions({ onGenerate, onCopy, loading, hasSummary }) {
  return (
    <div className="summary-actions">
      <button onClick={onGenerate} disabled={loading}>
        <RefreshCw size={16} />
        {loading ? "Generating..." : hasSummary ? "Regenerate" : "Generate Summary"}
      </button>

      <button onClick={onCopy} disabled={!hasSummary}>
        <Copy size={16} />
        Copy
      </button>
    </div>
  );
}