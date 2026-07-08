import React, { useEffect, useState } from "react";
import { View, Text, FlatList, StyleSheet } from "react-native";
import { insightsApi } from "../api/client";

export default function InsightsScreen() {
  const [insights, setInsights] = useState<any[]>([]);
  const [predictions, setPredictions] = useState<any[]>([]);

  useEffect(() => {
    insightsApi.list().then((r) => setInsights(r.data)).catch(() => setInsights([]));
    insightsApi.upcoming().then((r) => setPredictions(r.data)).catch(() => setPredictions([]));
  }, []);

  return (
    <View style={styles.container}>
      <Text style={styles.heading}>Pattern Intelligence</Text>
      <FlatList
        data={insights}
        keyExtractor={(item) => item.id}
        ListEmptyComponent={<Text style={styles.empty}>No patterns detected yet — keep logging.</Text>}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>{item.title}</Text>
            <Text style={styles.cardBody}>{item.body}</Text>
          </View>
        )}
      />

      <Text style={styles.heading}>Upcoming Predictions</Text>
      <FlatList
        data={predictions}
        keyExtractor={(item) => item.id}
        ListEmptyComponent={<Text style={styles.empty}>No predictions yet.</Text>}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>{item.prediction_type}</Text>
            <Text style={styles.cardBody}>
              {item.predicted_date} · confidence {Math.round((item.confidence ?? 0) * 100)}%
            </Text>
          </View>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#fff", padding: 16 },
  heading: { fontSize: 18, fontWeight: "700", color: "#2D1B4E", marginTop: 12, marginBottom: 8 },
  card: { backgroundColor: "#F3E8FF", borderRadius: 8, padding: 12, marginBottom: 8 },
  cardTitle: { fontWeight: "600", color: "#2D1B4E" },
  cardBody: { color: "#4B4B4B", marginTop: 4 },
  empty: { color: "#999" },
});
