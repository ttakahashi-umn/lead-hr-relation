// 制約（冪等に近づける: 存在すればスキップできないため、開発では手動 DROP も可）
CREATE CONSTRAINT person_id IF NOT EXISTS FOR (p:Person) REQUIRE p.id IS UNIQUE;
CREATE CONSTRAINT deal_id IF NOT EXISTS FOR (d:Deal) REQUIRE d.id IS UNIQUE;

MATCH (n) DETACH DELETE n;

CREATE (u:Person {id: 'user-001', display_name: 'ログインユーザー'});
CREATE (p2:Person {id: 'user-002', display_name: '佐藤'});
CREATE (p3:Person {id: 'user-003', display_name: '鈴木'});

CREATE (d1:Deal {id: 'deal-001', title: 'A社 新規提案'});
CREATE (d2:Deal {id: 'deal-002', title: 'B社  PoC'});

MATCH (u:Person {id: 'user-001'}), (d1:Deal {id: 'deal-001'})
CREATE (u)-[:ASSIGNED_TO {role: 'SALES'}]->(d1);

MATCH (p2:Person {id: 'user-002'}), (d1:Deal {id: 'deal-001'})
CREATE (p2)-[:ASSIGNED_TO {role: 'SYSTEMS_DEVELOPMENT'}]->(d1);

MATCH (p3:Person {id: 'user-003'}), (d1:Deal {id: 'deal-001'})
CREATE (p3)-[:ASSIGNED_TO {role: 'DESIGN'}]->(d1);

MATCH (u:Person {id: 'user-001'}), (d2:Deal {id: 'deal-002'})
CREATE (u)-[:ASSIGNED_TO {role: 'BUSINESS_DEVELOPMENT'}]->(d2);
