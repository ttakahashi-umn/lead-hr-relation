import { Link } from "react-router-dom";

export function ScopeHelpPage() {
  return (
    <main style={{ padding: "1.5rem", maxWidth: "720px", margin: "0 auto" }}>
      <h1>自分にスコープされた商談について</h1>
      <p>
        本画面では、<strong>ログイン中のユーザー（開発時は固定のユーザー ID）</strong>
        が商談にアサインされている案件だけを表示します。他のメンバーの商談は表示されません。
      </p>
      <p>
        詳細な運用ルール（主担当の定義、兼務の扱いなど）は運用ドキュメントに従います。画面上の役割は
        営業・ビジネス開発・システム開発・デザイン・AI/BigData 担当の5区分に限定されます。
      </p>
      <p>
        <Link to="/deals">商談一覧へ戻る</Link>
      </p>
    </main>
  );
}
