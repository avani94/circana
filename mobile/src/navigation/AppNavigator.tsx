import React from "react";
import { NavigationContainer } from "@react-navigation/native";
import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";
import { useAuth } from "../context/AuthContext";
import AuthScreen from "../screens/AuthScreen";
import ChatScreen from "../screens/ChatScreen";
import LogScreen from "../screens/LogScreen";
import CycleCalendarScreen from "../screens/CycleCalendarScreen";
import InsightsScreen from "../screens/InsightsScreen";
import LabUploadScreen from "../screens/LabUploadScreen";
import MenopauseScreen from "../screens/MenopauseScreen";

const Tab = createBottomTabNavigator();

export default function AppNavigator() {
  const { isAuthenticated, loading } = useAuth();

  if (loading) return null;
  if (!isAuthenticated) return <AuthScreen />;

  return (
    <NavigationContainer>
      <Tab.Navigator screenOptions={{ tabBarActiveTintColor: "#8B5CF6" }}>
        <Tab.Screen name="Chat" component={ChatScreen} />
        <Tab.Screen name="Log" component={LogScreen} />
        <Tab.Screen name="Cycle" component={CycleCalendarScreen} />
        <Tab.Screen name="Labs" component={LabUploadScreen} />
        <Tab.Screen name="Menopause" component={MenopauseScreen} />
        <Tab.Screen name="Insights" component={InsightsScreen} />
      </Tab.Navigator>
    </NavigationContainer>
  );
}
