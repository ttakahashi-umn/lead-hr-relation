import { Navigate, Route, Routes } from "react-router-dom";
import { DealsPage } from "./pages/DealsPage";
import { ScopeHelpPage } from "./pages/ScopeHelpPage";

export function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/deals" replace />} />
      <Route path="/deals" element={<DealsPage />} />
      <Route path="/help/scope" element={<ScopeHelpPage />} />
    </Routes>
  );
}
