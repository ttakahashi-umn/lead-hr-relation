import { Link } from "react-router-dom";

export function ScopeHelpLink() {
  return (
    <p style={{ marginTop: "1rem" }}>
      <Link to="/help/scope">自分にスコープされた商談とは？</Link>
    </p>
  );
}
