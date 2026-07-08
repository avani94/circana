import React, { useState, useCallback } from "react";
import { View, Text, TextInput, TouchableOpacity, StyleSheet, ScrollView } from "react-native";
import { logsApi } from "../api/client";
import VoiceRecorder from "../components/VoiceRecorder";
import PhotoLogger from "../components/PhotoLogger";

export default function LogScreen() {
  const [note, setNote] = useState("");
  const [energy, setEnergy] = useState(5);
  const [saved, setSaved] = useState(false);

  const refresh = useCallback(() => setSaved(true), []);

  async function saveTextLog() {
    await logsApi.text({ note, energy_level: energy });
    setNote("");
    setSaved(true);
  }

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: 16 }}>
      <Text style={styles.heading}>Log how you're feeling</Text>

      <Text style={styles.label}>Energy level: {energy}/10</Text>
      <View style={styles.energyRow}>
        {Array.from({ length: 10 }, (_, i) => i + 1).map((n) => (
          <TouchableOpacity key={n} onPress={() => setEnergy(n)} style={[styles.energyDot, n <= energy && styles.energyDotActive]} />
        ))}
      </View>

      <TextInput
        style={styles.textArea}
        placeholder="I have a headache, feeling bloated..."
        value={note}
        onChangeText={setNote}
        multiline
      />
      <TouchableOpacity style={styles.saveButton} onPress={saveTextLog}>
        <Text style={styles.saveText}>Save text log</Text>
      </TouchableOpacity>

      <View style={styles.row}>
        <VoiceRecorder onLogged={refresh} />
      </View>
      <View style={styles.row}>
        <PhotoLogger context="meal" onLogged={refresh} />
      </View>

      {saved && <Text style={styles.savedText}>Logged ✓</Text>}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#fff" },
  heading: { fontSize: 22, fontWeight: "700", marginBottom: 16, color: "#2D1B4E" },
  label: { marginBottom: 8, color: "#2D1B4E" },
  energyRow: { flexDirection: "row", marginBottom: 16 },
  energyDot: { width: 20, height: 20, borderRadius: 10, backgroundColor: "#F3E8FF", marginRight: 6 },
  energyDotActive: { backgroundColor: "#8B5CF6" },
  textArea: { backgroundColor: "#F3E8FF", borderRadius: 8, padding: 12, minHeight: 100, marginBottom: 12, textAlignVertical: "top" },
  saveButton: { backgroundColor: "#8B5CF6", borderRadius: 8, padding: 14, alignItems: "center", marginBottom: 20 },
  saveText: { color: "#fff", fontWeight: "600" },
  row: { marginBottom: 12 },
  savedText: { color: "#16A34A", textAlign: "center", marginTop: 8 },
});
