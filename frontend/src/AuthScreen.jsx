import { useState } from "react";

import {
  registerWithEmail,
  loginWithEmail,
  loginWithGoogle,
} from "./services/auth";

export default function AuthScreen() {
  const [isSignup, setIsSignup] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      if (isSignup) {
        await registerWithEmail(email, password);
      } else {
        await loginWithEmail(email, password);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleGoogle = async () => {
    setError("");
    setLoading(true);

    try {
      await loginWithGoogle();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const styles = {
    page: {
      minHeight: "100vh",
      display: "flex",
      justifyContent: "center",
      alignItems: "center",
      background: "#f4f7fc",
      fontFamily: "Inter, Arial, sans-serif",
      padding: "20px",
    },
    card: {
      background: "#ffffff",
      width: "100%",
      maxWidth: "420px",
      padding: "40px",
      borderRadius: "18px",
      boxShadow: "0 12px 45px rgba(20,40,80,0.08)",
    },
    heading: {
      fontSize: "28px",
      fontWeight: "750",
      color: "#17243a",
      marginBottom: "8px",
    },
    subtitle: {
      color: "#718096",
      marginBottom: "28px",
      fontSize: "14px",
    },
    input: {
      width: "100%",
      padding: "13px",
      marginTop: "8px",
      marginBottom: "18px",
      border: "1px solid #dce3ed",
      borderRadius: "9px",
      fontSize: "14px",
      boxSizing: "border-box",
      color: "#17243a",
      backgroundColor: "#ffffff",
      caretColor: "#17243a",
    },
    button: {
      width: "100%",
      padding: "14px",
      border: "none",
      borderRadius: "9px",
      background: "#2864e8",
      color: "white",
      fontSize: "15px",
      fontWeight: "650",
      cursor: "pointer",
      marginTop: "8px",
    },
    google: {
      width: "100%",
      padding: "13px",
      border: "1px solid #dce3ed",
      borderRadius: "9px",
      background: "white",
      color: "#26344a",
      fontSize: "14px",
      fontWeight: "600",
      cursor: "pointer",
      marginTop: "18px",
    },
    label: {
      fontSize: "13px",
      fontWeight: "600",
      color: "#344054",
    },
    error: {
      background: "#fff0f0",
      color: "#c53030",
      padding: "12px",
      borderRadius: "8px",
      fontSize: "13px",
      marginBottom: "15px",
      overflowWrap: "anywhere",
    },
  };

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <div
          style={{
            textAlign: "center",
            fontSize: "27px",
            fontWeight: "800",
            color: "#2864e8",
            marginBottom: "25px",
          }}
        >
          NEXUS AI
          <div
            style={{
              fontSize: "12px",
              color: "#8492a6",
              fontWeight: "400",
            }}
          >
            Knowledge Assistant
          </div>
        </div>

        <h1 style={styles.heading}>
          {isSignup ? "Create your account" : "Welcome back"}
        </h1>

        <p style={styles.subtitle}>
          {isSignup
            ? "Create an account to access your private workspace."
            : "Sign in to continue to your workspace."}
        </p>

        {error && <div style={styles.error}>{error}</div>}

        <form onSubmit={handleSubmit}>
          <label style={styles.label}>Email address</label>

          <input
            style={styles.input}
            type="email"
            placeholder="you@example.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoComplete="email"
            required
          />

          <label style={styles.label}>Password</label>

          <input
            style={styles.input}
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete={isSignup ? "new-password" : "current-password"}
            minLength={6}
            required
          />

          <button
            type="submit"
            style={{
              ...styles.button,
              opacity: loading ? 0.65 : 1,
            }}
            disabled={loading}
          >
            {loading
              ? "Please wait..."
              : isSignup
                ? "Create Account"
                : "Sign In"}
          </button>
        </form>

        <div
          style={{
            textAlign: "center",
            color: "#98a2b3",
            margin: "20px 0",
            fontSize: "13px",
          }}
        >
          OR
        </div>

        <button style={styles.google} onClick={handleGoogle} disabled={loading}>
          Continue with Google
        </button>

        <p
          style={{
            textAlign: "center",
            marginTop: "25px",
            fontSize: "14px",
            color: "#667085",
          }}
        >
          {isSignup ? "Already have an account? " : "Don't have an account? "}

          <button
            type="button"
            onClick={() => {
              setIsSignup(!isSignup);
              setError("");
            }}
            style={{
              border: "none",
              background: "none",
              color: "#2864e8",
              fontWeight: "700",
              cursor: "pointer",
            }}
          >
            {isSignup ? "Sign In" : "Sign Up"}
          </button>
        </p>
      </div>
    </div>
  );
}
