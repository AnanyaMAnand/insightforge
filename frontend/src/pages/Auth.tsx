import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Activity, LockKeyhole, Mail, User } from "lucide-react";
import { login, register, saveSession } from "../services/auth";

export default function Auth() {
  const navigate = useNavigate();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async () => {
    setError("");
    if (mode === "register" && password.length < 12) {
      setError("Use at least 12 characters for your password.");
      return;
    }
    setLoading(true);
    try {
      const response = mode === "login"
        ? await login(email, password)
        : await register(name, email, password);
      saveSession(response);
      navigate("/overview");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Authentication failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="auth-page">
      <section className="auth-card">
        <div className="auth-brand"><span className="brand-mark"><Activity size={18} /></span> InsightForge</div>
        <h1>{mode === "login" ? "Welcome back" : "Create your workspace"}</h1>
        <p>{mode === "login" ? "Sign in to continue to your analysis workspace." : "Start securely analyzing your data and documents."}</p>

        {mode === "register" && (
          <label className="auth-field"><span>Name</span><div><User size={16} /><input value={name} onChange={e => setName(e.target.value)} placeholder="Your name" /></div></label>
        )}
        <label className="auth-field"><span>Email</span><div><Mail size={16} /><input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@company.com" /></div></label>
        <label className="auth-field"><span>Password</span><div><LockKeyhole size={16} /><input type="password" autoComplete={mode === "register" ? "new-password" : "current-password"} minLength={mode === "register" ? 12 : undefined} value={password} onChange={e => setPassword(e.target.value)} placeholder={mode === "register" ? "At least 12 characters" : "Your password"} /></div></label>
        {error && <p className="upload-error" role="alert">{error}</p>}
        <button className="if-button if-button--primary if-button--md auth-submit" onClick={submit} disabled={loading || !email || !password || (mode === "register" && !name)}>
          {loading ? "Please wait..." : mode === "login" ? "Sign in" : "Create account"}
        </button>
        <button className="auth-switch" onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "New here? Create an account" : "Already have an account? Sign in"}
        </button>
      </section>
    </main>
  );
}
