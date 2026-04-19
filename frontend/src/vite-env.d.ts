/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** 未設定または空のときは同一オリジンの `/api` を使う（Docker の Nginx 経由など） */
  readonly VITE_API_BASE_URL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
