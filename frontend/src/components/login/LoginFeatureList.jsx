import { MessageSquare, Sparkles, BarChart3, ShieldCheck } from "lucide-react";

const features = [
  {
    icon: <MessageSquare size={18} />,
    title: "Chat with your documents",
    desc: "Ask anything and get accurate answers.",
  },
  {
    icon: <Sparkles size={18} />,
    title: "AI-Powered Summaries",
    desc: "Get concise summaries and key insights.",
  },
  {
    icon: <BarChart3 size={18} />,
    title: "Analyze & Visualize",
    desc: "Extract data and generate smart analytics.",
  },
  {
    icon: <ShieldCheck size={18} />,
    title: "Secure & Private",
    desc: "Your data is encrypted and always private.",
  },
];

export default function LoginFeatureList() {
  return (
    <div className="login-features">
      {features.map((feature) => (
        <div className="login-feature" key={feature.title}>
          <div className="login-feature-icon">{feature.icon}</div>
          <div>
            <p className="login-feature-title">{feature.title}</p>
            <p className="login-feature-desc">{feature.desc}</p>
          </div>
        </div>
      ))}
    </div>
  );
}