import React, { useEffect, useState } from "react";
import { View, Text, StyleSheet, TouchableOpacity } from "react-native";
import { Calendar } from "react-native-calendars";
import { cyclesApi } from "../api/client";

export default function CycleCalendarScreen() {
  const [current, setCurrent] = useState<any>(null);

  useEffect(() => {
    cyclesApi.current().then((r) => setCurrent(r.data)).catch(() => setCurrent(null));
  }, []);

  async function logPeriodStart() {
    const today = new Date().toISOString().slice(0, 10);
    await cyclesApi.start(today);
    const r = await cyclesApi.current();
    setCurrent(r.data);
  }

  return (
    <View style={styles.container}>
      <Calendar theme={{ selectedDayBackgroundColor: "#8B5CF6", todayTextColor: "#8B5CF6" }} />
      {current ? (
        <Text style={styles.status}>
          Day {current.cycle_day ?? "?"} · {current.phase ?? "unknown phase"}
        </Text>
      ) : (
        <Text style={styles.status}>No cycle logged yet</Text>
      )}
      <TouchableOpacity style={styles.button} onPress={logPeriodStart}>
        <Text style={styles.buttonText}>Log period start (today)</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#fff", padding: 16 },
  status: { marginTop: 16, fontSize: 16, color: "#2D1B4E", textAlign: "center" },
  button: { backgroundColor: "#8B5CF6", borderRadius: 8, padding: 14, alignItems: "center", marginTop: 20 },
  buttonText: { color: "#fff", fontWeight: "600" },
});
