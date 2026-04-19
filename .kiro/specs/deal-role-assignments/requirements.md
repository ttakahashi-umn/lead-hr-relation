# Requirements Document

## Project Description (Input)

(a) **誰が困るか**: 商談に関与するログインユーザー。自分に割り振られた商談について、関係者構成をすぐ把握したい。

(b) **いまどうなっているか**: ツール未整備または情報が散在しており、誰がどの役割でアサインされているかを一画面で確認しづらい。プロダクト方針として「自分」はログインユーザーに限定し、商談への役割は営業・ビジネス開発・システム開発・デザイン・AI／BigData 担当の5区分に揃える。現場の職能名（例: 技術支援）はこの5区分へのマッピングで表現し、区分そのものには「技術支援」枠を増やさない。

(c) **何が変わればよいか**: 上記ユーザーが、自分にスコープされた商談について、**誰がどの標準役割でアサインされているか**をアプリ上で確認できるようになる（まずは読み取り中心。商談の詳細な「状態」や編集は本スペックの主目的からは外す）。

## Introduction

本仕様は、**ログインユーザーにスコープされた商談**について、各商談に対する**標準5役割（営業／ビジネス開発／システム開発／デザイン／AI／BigData 担当）ごとのアサイン**を、ユーザーが把握できるようにするための要件を定義する。データの取得元や内部構造は設計フェーズで決定し、本書は利用者から観測できる振る舞いに限定する。

## Boundary Context

- **In scope**: 認証済みユーザーが、自分に関係する商談の集合を閲覧し、各商談について標準5役割に紐づく担当者（0人または複数）を確認できること。読み取りが主で、割当の変更や商談ステージの主眼化は含めない。
- **Out of scope**: 商談やアサインの編集、再アサイン、マネージャー等による他人の全商談の横断閲覧、標準5役割以外の区分の追加、「技術支援」を区分として追加すること、商談パイプライン上の詳細状態や活動履歴を主目的とした表示。
- **Adjacent expectations**: 認証基盤および商談データの供給元（将来の IdP／CRM／社内マスタ等）は本機能の前提となるが、接続方式や同期周期の詳細は本書では所有しない。職能名と5区分の対応ルールは運用ドキュメントまたは本リポジトリの別節で保守され、画面上の表示ラベルは標準5区分に従う。

## Requirements

### Requirement 1: 認証と表示スコープ

**Objective:** As a ログインユーザー, I want 自分に関係する商談だけが表示されること, so that 他人の商談情報を誤って閲覧しない。

#### Acceptance Criteria

1. If 利用者が未認証であるとき、the lead-hr-relation application shall 商談および役割アサインの内容を表示しない。
2. When 利用者が認証済みであるとき、the lead-hr-relation application shall 当該利用者にスコープされた商談のみを、本仕様の閲覧対象として扱う。
3. The lead-hr-relation application shall 「自分にスコープされた商談」の判定ルールを、利用者が説明なしで誤解しない文言またはヘルプで参照できるようにする（ルール本文の詳細は運用側文書に委ねてよいが、画面上で参照導線を持つこと）。

### Requirement 2: 商談の識別と一覧導線

**Objective:** As a ログインユーザー, I want 対象商談を一覧から識別できること, so that どの案件についてのアサインかを取り違えない。

#### Acceptance Criteria

1. When ログインユーザーが本機能の商談一覧（またはそれに相当する導線）を開いたとき、the lead-hr-relation application shall 自分にスコープされた商談を、少なくとも1件以上存在する場合は一覧で提示する。
2. When 一覧に商談が表示されるとき、the lead-hr-relation application shall 各項目について、ユーザーが商談を他と区別できる識別情報（名称、番号、ラベル等のいずれか）を表示する。
3. If 自分にスコープされた商談が0件であるとき、the lead-hr-relation application shall 対象がないことを明示し、空である理由が誤解されない文言を表示する。

### Requirement 3: 標準5役割アサインの表示

**Objective:** As a ログインユーザー, I want 各商談で誰がどの標準役割にアサインされているか分かること, so that 連携やフォロー担当の判断ができる。

#### Acceptance Criteria

1. The lead-hr-relation application shall 各対象商談について、標準5役割（営業、ビジネス開発、システム開発、デザイン、AI／BigData 担当）それぞれについて、担当者の有無をユーザーが判別できる形で表示する。
2. When ある標準役割に担当者が1名存在するとき、the lead-hr-relation application shall その人物を識別できる情報（氏名、表示名、または社内で通用する識別子のいずれか）を当該役割に紐づけて表示する。
3. When ある標準役割に複数の担当者が存在するとき、the lead-hr-relation application shall 全員を識別できる情報として一覧し、同一役割内で区別できるようにする。
4. When ある標準役割に担当者が存在しないとき、the lead-hr-relation application shall 「未割当」または同等の意味が伝わる表示を当該役割に対して行う。
5. The lead-hr-relation application shall 画面上の役割ラベルを、標準5役割の名称（または利用者が理解できる短い別名）に限定し、「技術支援」など標準5役割に含まれない区分名を新たな役割カテゴリとして追加表示しない。

### Requirement 4: データ取得中・失敗時の利用者向け挙動

**Objective:** As a ログインユーザー, I want 読み込みや失敗時に状況が分かること, so that 誤った前提で操作を続けない。

#### Acceptance Criteria

1. While 一覧または商談詳細に必要なデータの取得が完了していない間、the lead-hr-relation application shall ユーザーが待機中であると認識できる表示を行う。
2. If データ取得に失敗したとき、the lead-hr-relation application shall エラーが発生したことを明示し、再試行または安全な離脱のいずれかをユーザーが選択できる導線を提供する。
3. If 再試行後もデータ取得に失敗したとき、the lead-hr-relation application shall 前項と同程度に分かりやすい説明を維持し、機微情報（内部エラー詳細や認証情報）を画面に露出しない。

### Requirement 5: 主観的な「状態」情報の扱い

**Objective:** As a プロダクトオーナー, I want 本仕様の焦点をアサイン可視化に保つこと, so that 後続フェーズで商談状態を拡張しやすい。

#### Acceptance Criteria

1. The lead-hr-relation application shall 商談のパイプライン段階、直近活動、期限など、商談の進行状態を主眼とした情報を、本仕様の必須要素としては要求しない。
2. Where 上記のような状態情報が同じ画面に併記される場合があるとき、the lead-hr-relation application shall ユーザーが標準5役割のアサイン情報に到達できる導線を失わないようにする。

## 関連ドキュメント

- 担当者（人物）の登録に関するユーザーストーリー（ユーザー名・標準5役割・所属部署テキスト）: [`user-stories-person-registration.md`](./user-stories-person-registration.md)
