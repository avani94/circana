import React from "react";
import { View, Text, StyleSheet } from "react-native";

export default function MessageBubble({ role, text }: { role: "user" | "assistant"; text: string }) {
  const isUser = role === "user";
  return (
    <View style={[styles.bubble, isUser ? styles.userBubble : styles.assistantBubble]}>
      <Text style={isUser ? styles.userText : styles.assistantText}>{text}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  bubble: { maxWidth: "80%", padding: 12, borderRadius: 12, marginVertical: 4 },
  userBubble: { alignSelf: "flex-end", backgroundColor: "#8B5CF6" },
  assistantBubble: { alignSelf: "flex-start", backgroundColor: "#F3E8FF" },
  userText: { color: "#fff" },
  assistantText: { color: "#2D1B4E" },
});
