export type PersonDto = {
  id: string;
  display_name: string;
};

export type DealDto = {
  id: string;
  title: string;
  assignments: Record<string, PersonDto[]>;
};

/** 空文字 = 同一オリジン（Docker の Nginx が /api をバックエンドへプロキシ） */
function apiBase(): string {
  const raw = import.meta.env.VITE_API_BASE_URL;
  if (raw === undefined || raw === "") {
    return "";
  }
  return String(raw).replace(/\/$/, "");
}

export async function fetchDeals(userId: string): Promise<DealDto[]> {
  const base = apiBase();
  const url = base ? `${base}/api/deals` : "/api/deals";
  const res = await fetch(url, {
    headers: {
      "X-User-Id": userId,
    },
    credentials: "omit",
  });
  if (res.status === 401) {
    throw new Error("認証が必要です（X-User-Id）");
  }
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || "データを取得できませんでした");
  }
  return (await res.json()) as DealDto[];
}
