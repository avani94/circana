import React, { useState } from "react";
import { View, Text, TextInput, TouchableOpacity, StyleSheet } from "react-native";
import { useAuth } from "../context/AuthContext";

export default function AuthScreen() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [error, setError] = useState<string | null>(null);
  const { login, signup } = useAuth();

  async function handleSubmit() {
    setError(null);
    try {
      if (mode === "login") await login(email, password);
      else await signup(email, password);
    } catch (e: any) {
      setError(e?.response?.data?.detail ?? "Something went wrong");
    }
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Circana</Text>
      <Text style={styles.subtitle}>Your body has patterns. Circana finds them.</Text>

      <TextInput
        style={styles.input}
        placeholder="Email"
        autoCapitalize="none"
        keyboardType="email-address"
        value={email}
        onChangeText={setEmail}
      />
      <TextInput
        style={styles.input}
        placeholder="Password"
        secureTextEntry
        value={password}
        onChangeText={setPassword}
      />

      {error && <Text style={styles.error}>{error}</Text>}

      <TouchableOpacity style={styles.button} onPress={handleSubmit}>
        <Text style={styles.buttonText}>{mode === "login" ? "Log In" : "Sign Up"}</Text>
      </TouchableOpacity>

      <TouchableOpacity onPress={() => setMode(mode === "login" ? "signup" : "login")}>
        <Text style={styles.switchText}>
          {mode === "login" ? "Need an account? Sign up" : "Have an account? Log in"}
        </Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, justifyContent: "center", padding: 24, backgroundColor: "#2D1B4E" },
  title: { fontSize: 36, fontWeight: "700", color: "#fff", textAlign: "center" },
  subtitle: { fontSize: 14, color: "#C9B8E8", textAlign: "center", marginBottom: 32 },
  input: { backgroundColor: "#fff", borderRadius: 8, padding: 14, marginBottom: 12 },
  button: { backgroundColor: "#8B5CF6", borderRadius: 8, padding: 16, alignItems: "center", marginTop: 8 },
  buttonText: { color: "#fff", fontWeight: "600", fontSize: 16 },
  switchText: { color: "#C9B8E8", textAlign: "center", marginTop: 16 },
  error: { color: "#FCA5A5", textAlign: "center", marginBottom: 8 },
});
