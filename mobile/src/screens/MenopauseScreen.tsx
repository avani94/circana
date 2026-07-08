import React, { useEffect, useState } from "react";
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from "react-native";
import { menopauseApi } from "../api/client";

export default function MenopauseScreen() {
  const [assessment, setAssessment] = useState<any>(null);

  async function loadAssessment() {
    const r = await menopauseApi.assessment();
    setAssessment(r.data);
  }

  useEffect(() => {
    loadAssessment().catch(() => setAssessment(null));
  }, []);

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: 16 }}>
      <Text style={styles.heading}>Menopause Tracking</Text>

      {assessment ? (
        <View style={styles.card}>
          <Text style={styles.stage}>{assessment.stage?.replace("_", " ")}</Text>
          <Text style={styles.confidence}>Confidence: {Math.round((assessment.stage_confidence ?? 0) * 100)}%</Text>
          {assessment.estimated_year_low && (
            <Text style={styles.timeline}>
              Estimated: {assessment.estimated_year_low}–{assessment.estimated_year_high}
            </Text>
          )}
        </View>
      ) : (
        <Text style={styles.empty}>No assessment yet.</Text>
      )}

      <TouchableOpacity style={styles.button} onPress={loadAssessment}>
        <Text style={styles.buttonText}>Refresh assessment</Text>
      </TouchableOpacity>

      <Text style={styles.disclaimer}>
        Circana is a wellness and educational tool, not a medical device. Discuss lab
        interpretations and menopause predictions with a qualified healthcare provider.
      </Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#fff" },
  heading: { fontSize: 22, fontWeight: "700", color: "#2D1B4E", marginBottom: 16 },
  card: { backgroundColor: "#F3E8FF", borderRadius: 12, padding: 16, marginBottom: 16 },
  stage: { fontSize: 20, fontWeight: "700", color: "#2D1B4E", textTransform: "capitalize" },
  confidence: { color: "#4B4B4B", marginTop: 4 },
  timeline: { color: "#4B4B4B", marginTop: 4 },
  button: { backgroundColor: "#8B5CF6", borderRadius: 8, padding: 14, alignItems: "center", marginBottom: 20 },
  buttonText: { color: "#fff", fontWeight: "600" },
  empty: { color: "#999", marginBottom: 16 },
  disclaimer: { fontSize: 12, color: "#999", fontStyle: "italic" },
});
