import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Lock, Mail, User, Eye, EyeOff } from "lucide-react";
import { useAuth } from "../../context/AuthContext";
import LoginInput from "./LoginInput";

export default function LoginForm() {
  const navigate = useNavigate();
  const { login, register } = useAuth();

  const [isLogin, setIsLogin] = useState(true);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);

  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);

    try {
      if (isLogin) {
        await login(email, password);
      } else {
        await register(fullName, email, password);
      }

      navigate("/workspace");
    } catch (error) {
      alert(error.response?.data?.detail || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="login-form-panel">
      <div className="login-card-wrap">
        <form className="login-card" onSubmit={handleSubmit}>
          <div className="login-card-header">
            <h2>{isLogin ? "Welcome Back" : "Create account"}</h2>
            <p>
              {isLogin
                ? "Sign in to your account to continue"
                : "Create your DocuMind AI workspace."}
            </p>
          </div>

          {!isLogin && (
            <LoginInput
              label="Full Name"
              icon={<User size={18} />}
              placeholder="Enter your full name"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
            />
          )}

          <LoginInput
            label="Email Address"
            icon={<Mail size={18} />}
            type="email"
            placeholder="Enter your email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />

          <LoginInput
            label="Password"
            icon={<Lock size={18} />}
            type={showPassword ? "text" : "password"}
            placeholder="Enter your password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            rightSlot={
              <button
                type="button"
                className="login-input-toggle"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            }
          />

          {isLogin && (
            <div className="login-forgot-row">
              <button type="button">Forgot password?</button>
            </div>
          )}

          <button className="login-submit" type="submit" disabled={loading}>
            {loading ? "Please wait..." : isLogin ? "Sign In" : "Create account"}
          </button>

          <p className="login-switch">
            {isLogin ? "Don’t have an account?" : "Already have an account?"}

            <button type="button" onClick={() => setIsLogin(!isLogin)}>
              {isLogin ? "Sign up" : "Sign in"}
            </button>
          </p>
        </form>

        <p className="login-footer">© 2025 DocuMind AI. All rights reserved.</p>
      </div>
    </section>
  );
}