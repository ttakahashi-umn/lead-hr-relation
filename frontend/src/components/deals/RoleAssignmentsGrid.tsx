import type { DealDto } from "@/api/dealsClient";

const ROLE_ORDER = [
  "SALES",
  "BUSINESS_DEVELOPMENT",
  "SYSTEMS_DEVELOPMENT",
  "DESIGN",
  "AI_BIGDATA",
] as const;

const ROLE_HEADER: Record<(typeof ROLE_ORDER)[number], string> = {
  SALES: "営業",
  BUSINESS_DEVELOPMENT: "ビジネス開発",
  SYSTEMS_DEVELOPMENT: "システム開発",
  DESIGN: "デザイン",
  AI_BIGDATA: "AI / BigData 担当",
};

type Props = {
  deal: DealDto;
};

export function RoleAssignmentsGrid({ deal }: Props) {
  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: `160px repeat(${ROLE_ORDER.length}, minmax(120px, 1fr))`,
        gap: "0.5rem",
        alignItems: "start",
      }}
    >
      <div style={{ fontWeight: 600 }}>{deal.title}</div>
      {ROLE_ORDER.map((role) => (
        <div key={role} style={{ borderLeft: "1px solid #ddd", paddingLeft: "0.5rem" }}>
          <div style={{ fontSize: "0.75rem", color: "#555" }}>{ROLE_HEADER[role]}</div>
          <ul style={{ margin: 0, paddingLeft: "1rem" }}>
            {(deal.assignments[role] ?? []).length === 0 ? (
              <li>未割当</li>
            ) : (
              (deal.assignments[role] ?? []).map((p) => (
                <li key={p.id}>
                  {p.display_name} <span style={{ color: "#888" }}>({p.id})</span>
                </li>
              ))
            )}
          </ul>
        </div>
      ))}
    </div>
  );
}
