import type { DealDto } from "@/api/dealsClient";
import { DealRow } from "./DealRow";

type Props = {
  deals: DealDto[];
};

export function DealList({ deals }: Props) {
  return (
    <section>
      {deals.map((d) => (
        <DealRow key={d.id} deal={d} />
      ))}
    </section>
  );
}
