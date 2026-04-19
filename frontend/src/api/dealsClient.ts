export type PersonDto = {
  id: string;
  display_name: string;
};

export type DealDto = {
  id: string;
  title: string;
  assignments: Record<string, PersonDto[]>;
};

function apiBase(): string {
  const base = import.meta.env.VITE_API_BASE_URL;
  if (!base) {
    throw new Error("VITE_API_BASE_URL が未設定です");
  }
  return base.replace(/\/$/, "");
}

export async function fetchDeals(userId: string): Promise<DealDto[]> {
  const res = await fetch(`${apiBase()}/api/deals`, {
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
