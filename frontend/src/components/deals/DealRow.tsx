import type { DealDto } from "@/api/dealsClient";
import { RoleAssignmentsGrid } from "./RoleAssignmentsGrid";

type Props = {
  deal: DealDto;
};

export function DealRow({ deal }: Props) {
  return (
    <article style={{ marginBottom: "1.5rem" }}>
      <RoleAssignmentsGrid deal={deal} />
    </article>
  );
}
