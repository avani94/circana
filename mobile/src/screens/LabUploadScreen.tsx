import React, { useEffect, useState } from "react";
import { View, Text, TouchableOpacity, FlatList, StyleSheet } from "react-native";
import * as ImagePicker from "expo-image-picker";
import { api, labsApi } from "../api/client";

export default function LabUploadScreen() {
  const [history, setHistory] = useState<any[]>([]);

  useEffect(() => {
    labsApi.history().then((r) => setHistory(r.data)).catch(() => setHistory([]));
  }, []);

  async function uploadLabPhoto() {
    const result = await ImagePicker.launchImageLibraryAsync({ quality: 0.8 });
    if (result.canceled || !result.assets?.[0]) return;

    const asset = result.assets[0];
    const formData = new FormData();
    formData.append("file", { uri: asset.uri, name: "lab.jpg", type: "image/jpeg" } as any);
    await api.post("/labs/upload", formData, { headers: { "Content-Type": "multipart/form-data" } });

    const r = await labsApi.history();
    setHistory(r.data);
  }

  return (
    <View style={styles.container}>
      <Text style={styles.heading}>Lab Results</Text>
      <TouchableOpacity style={styles.button} onPress={uploadLabPhoto}>
        <Text style={styles.buttonText}>Upload lab report (PDF/photo)</Text>
      </TouchableOpacity>

      <FlatList
        data={history}
        keyExtractor={(item) => item.id}
        ListEmptyComponent={<Text style={styles.empty}>No lab results uploaded yet.</Text>}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>{item.test_date}</Text>
            <Text style={styles.cardBody}>{Object.keys(item.biomarkers ?? {}).join(", ")}</Text>
          </View>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#fff", padding: 16 },
  heading: { fontSize: 22, fontWeight: "700", color: "#2D1B4E", marginBottom: 16 },
  button: { backgroundColor: "#8B5CF6", borderRadius: 8, padding: 14, alignItems: "center", marginBottom: 16 },
  buttonText: { color: "#fff", fontWeight: "600" },
  card: { backgroundColor: "#F3E8FF", borderRadius: 8, padding: 12, marginBottom: 8 },
  cardTitle: { fontWeight: "600", color: "#2D1B4E" },
  cardBody: { color: "#4B4B4B", marginTop: 4 },
  empty: { color: "#999" },
});
