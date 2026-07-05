import LoginBrandPanel from "./LoginBrandPanel";
import LoginForm from "./LoginForm";

export default function LoginLayout() {
  return (
    <div className="login-page">
      <LoginBrandPanel />
      <LoginForm />
    </div>
  );
}