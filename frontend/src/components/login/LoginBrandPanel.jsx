import { FileText } from "lucide-react";
import LoginFeatureList from "./LoginFeatureList";

export default function LoginBrandPanel() {
  return (
    <section className="login-brand-panel">
      <div className="login-logo">
        <div className="login-logo-icon">
          <FileText size={24} />
        </div>
        <div className="login-logo-text">
          <span>DocuMind AI</span>
          <span className="login-logo-sub">AI Document Reader</span>
        </div>
      </div>

      <div className="login-brand-content">
        <h1>
          Understand Documents.
          <span>Unlock Knowledge.</span>
        </h1>

        <p className="login-description">
          Upload any document and get AI-powered insights, summaries, key
          points, and more in seconds.
        </p>

        <LoginFeatureList />
      </div>

      <div className="login-illustration">
        {/* Replace with your own illustration / image */}
        <img
          src="/document-illustration.png"
          alt=""
          style={{ maxWidth: "320px", width: "100%" }}
        />
      </div>
    </section>
  );
}