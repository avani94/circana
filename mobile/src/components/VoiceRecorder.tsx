import React, { useState } from "react";
import { TouchableOpacity, Text, StyleSheet } from "react-native";
import { Audio } from "expo-av";
import { api } from "../api/client";

export default function VoiceRecorder({ onLogged }: { onLogged: () => void }) {
  const [recording, setRecording] = useState<Audio.Recording | null>(null);

  async function startRecording() {
    await Audio.requestPermissionsAsync();
    await Audio.setAudioModeAsync({ allowsRecordingIOS: true, playsInSilentModeIOS: true });
    const { recording: rec } = await Audio.Recording.createAsync(Audio.RecordingOptionsPresets.HIGH_QUALITY);
    setRecording(rec);
  }

  async function stopRecording() {
    if (!recording) return;
    await recording.stopAndUnloadAsync();
    const uri = recording.getURI();
    setRecording(null);
    if (!uri) return;

    const formData = new FormData();
    formData.append("audio", { uri, name: "log.m4a", type: "audio/m4a" } as any);
    await api.post("/logs/voice", formData, { headers: { "Content-Type": "multipart/form-data" } });
    onLogged();
  }

  return (
    <TouchableOpacity
      style={[styles.button, recording && styles.recording]}
      onPressIn={startRecording}
      onPressOut={stopRecording}
    >
      <Text style={styles.text}>{recording ? "Release to send" : "Hold to talk"}</Text>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  button: { backgroundColor: "#8B5CF6", borderRadius: 30, padding: 16, alignItems: "center" },
  recording: { backgroundColor: "#EF4444" },
  text: { color: "#fff", fontWeight: "600" },
});
