import React, { useState, useEffect, useRef } from "react";
import { View, FlatList, TextInput, TouchableOpacity, Text, StyleSheet, KeyboardAvoidingView, Platform } from "react-native";
import Constants from "expo-constants";
import * as SecureStore from "expo-secure-store";
import MessageBubble from "../components/MessageBubble";

type Message = { role: "user" | "assistant"; text: string };

const API_URL = Constants.expoConfig?.extra?.apiUrl ?? "http://localhost:8000";

export default function ChatScreen() {
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", text: "Hi, I'm Circana. Ask me anything about your cycle, energy, or symptoms." },
  ]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState<string | null>(null);
  const listRef = useRef<FlatList>(null);

  async function send() {
    if (!input.trim()) return;
    const userMessage = input.trim();
    setMessages((prev) => [...prev, { role: "user", text: userMessage }]);
    setInput("");

    const token = await SecureStore.getItemAsync("circana_token");
    const response = await fetch(`${API_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ message: userMessage, conversation_id: conversationId }),
    });

    // SSE parsing: read the stream, accumulate token events, show final text.
    const reader = response.body?.getReader();
    const decoder = new TextDecoder();
    let full = "";
    if (reader) {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        full += decoder.decode(value);
      }
    }
    const doneMatch = full.match(/"full_response":\s*"([\s\S]*?)"\}/);
    const finalText = doneMatch ? JSON.parse(`"${doneMatch[1]}"`) : full;
    setMessages((prev) => [...prev, { role: "assistant", text: finalText }]);
  }

  useEffect(() => {
    listRef.current?.scrollToEnd({ animated: true });
  }, [messages]);

  return (
    <KeyboardAvoidingView style={styles.container} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      <FlatList
        ref={listRef}
        data={messages}
        keyExtractor={(_, i) => String(i)}
        renderItem={({ item }) => <MessageBubble role={item.role} text={item.text} />}
        contentContainerStyle={styles.list}
      />
      <View style={styles.inputRow}>
        <TextInput
          style={styles.input}
          placeholder="Why am I always tired on day 22?"
          value={input}
          onChangeText={setInput}
          onSubmitEditing={send}
        />
        <TouchableOpacity style={styles.sendButton} onPress={send}>
          <Text style={styles.sendText}>Send</Text>
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#fff" },
  list: { padding: 16 },
  inputRow: { flexDirection: "row", padding: 12, borderTopWidth: 1, borderTopColor: "#eee" },
  input: { flex: 1, backgroundColor: "#F3E8FF", borderRadius: 20, paddingHorizontal: 16, paddingVertical: 10 },
  sendButton: { justifyContent: "center", paddingHorizontal: 16 },
  sendText: { color: "#8B5CF6", fontWeight: "700" },
});
