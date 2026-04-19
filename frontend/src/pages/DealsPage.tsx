import { useCallback, useEffect, useState } from "react";
import type { DealDto } from "@/api/dealsClient";
import { fetchDeals } from "@/api/dealsClient";
import { DealList } from "@/components/deals/DealList";
import { EmptyDealsState } from "@/components/deals/EmptyDealsState";
import { ErrorRetryPanel } from "@/components/deals/ErrorRetryPanel";
import { ScopeHelpLink } from "@/components/deals/ScopeHelpLink";

const DEV_USER_ID = "user-001";

export function DealsPage() {
  const [deals, setDeals] = useState<DealDto[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchDeals(DEV_USER_ID);
      setDeals(data);
    } catch (e) {
      setDeals(null);
      setError(e instanceof Error ? e.message : "エラーが発生しました");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <main style={{ padding: "1.5rem", maxWidth: "1200px", margin: "0 auto" }}>
      <h1>商談とアサイン</h1>
      <ScopeHelpLink />
      {loading && <p>読み込み中…</p>}
      {!loading && error && <ErrorRetryPanel message={error} onRetry={() => void load()} />}
      {!loading && !error && deals && deals.length === 0 && <EmptyDealsState />}
      {!loading && !error && deals && deals.length > 0 && <DealList deals={deals} />}
    </main>
  );
}
