import {
  Routes,
  Route,
  Navigate
} from "react-router-dom";

import AppShell
  from "./components/layout/AppShell";

import Overview
  from "./pages/Overview";

import Anomalies
  from "./pages/Anomalies";

import Performance
  from "./pages/Performance";

import RootCause
  from "./pages/RootCause";

import DataQuality
  from "./pages/DataQuality";

import Reports
  from "./pages/Reports";

import History
  from "./pages/History";

import Settings
  from "./pages/Settings";

import AnalystChat from "./pages/AnalystChat";
import DataExplorer from "./pages/DataExplorer";
import Auth from "./pages/Auth";
import { useQuery } from "@tanstack/react-query";
import api from "./services/api";

function AuthenticatedApp() {
  const session = useQuery({
    queryKey: ["current-user"],
    queryFn: async () => (await api.get("/api/v1/auth/me")).data,
    retry: false,
  });

  if (session.isLoading) {
    return <div className="state-panel">Checking your session...</div>;
  }
  if (session.isError) {
    return <Navigate to="/auth" replace />;
  }

  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<Navigate to="/overview" replace />} />
        <Route path="/overview" element={<Overview />} />
        <Route path="/anomalies" element={<Anomalies />} />
        <Route path="/performance" element={<Performance />} />
        <Route path="/root-cause" element={<RootCause />} />
        <Route path="/data-quality" element={<DataQuality />} />
        <Route path="/explorer" element={<DataExplorer />} />
        <Route path="/chat" element={<AnalystChat />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/history" element={<History />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="*" element={<Navigate to="/overview" replace />} />
      </Routes>
    </AppShell>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/auth" element={<Auth />} />
      <Route path="*" element={<AuthenticatedApp />} />
    </Routes>
  );
}
