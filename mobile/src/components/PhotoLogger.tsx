import React from "react";
import { TouchableOpacity, Text, StyleSheet } from "react-native";
import * as ImagePicker from "expo-image-picker";
import { api } from "../api/client";

export default function PhotoLogger({ context, onLogged }: { context: string; onLogged: () => void }) {
  async function pickAndUpload() {
    const permission = await ImagePicker.requestCameraPermissionsAsync();
    if (!permission.granted) return;

    const result = await ImagePicker.launchCameraAsync({ quality: 0.7 });
    if (result.canceled || !result.assets?.[0]) return;

    const asset = result.assets[0];
    const formData = new FormData();
    formData.append("image", { uri: asset.uri, name: "photo.jpg", type: "image/jpeg" } as any);
    formData.append("context", context);

    await api.post("/logs/photo", formData, { headers: { "Content-Type": "multipart/form-data" } });
    onLogged();
  }

  return (
    <TouchableOpacity style={styles.button} onPress={pickAndUpload}>
      <Text style={styles.text}>Snap a photo</Text>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  button: { backgroundColor: "#F3E8FF", borderRadius: 8, padding: 12, alignItems: "center" },
  text: { color: "#2D1B4E", fontWeight: "600" },
});
