// Neo4j Sample Data - Chapter 3 Specification
// Nodes: User, Product
// Edges: [:BUY], [:VIEW], [:SIMILAR]

// ========================================
// 1. CREATE USERS
// ========================================
CREATE (u1:User {id: 1, name: 'Nguyễn Văn A', email: 'nguyenvana@example.com'})
CREATE (u2:User {id: 2, name: 'Trần Thị B', email: 'tranthib@example.com'})
CREATE (u3:User {id: 3, name: 'Lê Văn C', email: 'levanc@example.com'})
CREATE (u4:User {id: 4, name: 'Phạm Thị D', email: 'phamthid@example.com'})
CREATE (u5:User {id: 5, name: 'Hoàng Văn E', email: 'hoangvane@example.com'});

// ========================================
// 2. CREATE PRODUCTS
// ========================================
CREATE (p1:Product {id: 1, name: 'Dell XPS 15 Laptop', category: 'Electronics', price: 25000000})
CREATE (p2:Product {id: 2, name: 'iPhone 15 Pro', category: 'Electronics', price: 28000000})
CREATE (p3:Product {id: 3, name: 'Samsung Galaxy S24', category: 'Electronics', price: 22000000})
CREATE (p4:Product {id: 4, name: 'iPad Pro', category: 'Electronics', price: 24000000})
CREATE (p5:Product {id: 5, name: 'Sony WH-1000XM5', category: 'Electronics', price: 8000000})
CREATE (p6:Product {id: 6, name: 'MacBook Pro', category: 'Electronics', price: 45000000})
CREATE (p7:Product {id: 7, name: 'AirPods Pro', category: 'Electronics', price: 6000000})
CREATE (p8:Product {id: 8, name: 'Samsung Monitor 27"', category: 'Electronics', price: 7000000})
CREATE (p9:Product {id: 9, name: 'Logitech MX Master 3', category: 'Electronics', price: 2000000})
CREATE (p10:Product {id: 10, name: 'Keychron K8 Keyboard', category: 'Electronics', price: 2500000});

// ========================================
// 3. CREATE [:BUY] RELATIONSHIPS
// ========================================
// User 1 mua
MATCH (u:User {id: 1}), (p:Product {id: 1})
CREATE (u)-[:BUY {order_id: 101, date: '2024-01-15'}]->(p);

MATCH (u:User {id: 1}), (p:Product {id: 5})
CREATE (u)-[:BUY {order_id: 101, date: '2024-01-15'}]->(p);

MATCH (u:User {id: 1}), (p:Product {id: 9})
CREATE (u)-[:BUY {order_id: 102, date: '2024-02-20'}]->(p);

// User 2 mua
MATCH (u:User {id: 2}), (p:Product {id: 2})
CREATE (u)-[:BUY {order_id: 103, date: '2024-01-20'}]->(p);

MATCH (u:User {id: 2}), (p:Product {id: 7})
CREATE (u)-[:BUY {order_id: 103, date: '2024-01-20'}]->(p);

MATCH (u:User {id: 2}), (p:Product {id: 6})
CREATE (u)-[:BUY {order_id: 104, date: '2024-03-10'}]->(p);

// User 3 mua
MATCH (u:User {id: 3}), (p:Product {id: 1})
CREATE (u)-[:BUY {order_id: 105, date: '2024-02-01'}]->(p);

MATCH (u:User {id: 3}), (p:Product {id: 8})
CREATE (u)-[:BUY {order_id: 105, date: '2024-02-01'}]->(p);

MATCH (u:User {id: 3}), (p:Product {id: 10})
CREATE (u)-[:BUY {order_id: 105, date: '2024-02-01'}]->(p);

// User 4 mua
MATCH (u:User {id: 4}), (p:Product {id: 3})
CREATE (u)-[:BUY {order_id: 106, date: '2024-02-15'}]->(p);

MATCH (u:User {id: 4}), (p:Product {id: 5})
CREATE (u)-[:BUY {order_id: 107, date: '2024-03-01'}]->(p);

// User 5 mua
MATCH (u:User {id: 5}), (p:Product {id: 4})
CREATE (u)-[:BUY {order_id: 108, date: '2024-03-05'}]->(p);

MATCH (u:User {id: 5}), (p:Product {id: 7})
CREATE (u)-[:BUY {order_id: 108, date: '2024-03-05'}]->(p);

// ========================================
// 4. CREATE [:VIEW] RELATIONSHIPS
// ========================================
MATCH (u:User {id: 1}), (p:Product {id: 6})
CREATE (u)-[:VIEW {date: '2024-01-10'}]->(p);

MATCH (u:User {id: 2}), (p:Product {id: 1})
CREATE (u)-[:VIEW {date: '2024-01-18'}]->(p);

MATCH (u:User {id: 3}), (p:Product {id: 2})
CREATE (u)-[:VIEW {date: '2024-01-25'}]->(p);

MATCH (u:User {id: 4}), (p:Product {id: 4})
CREATE (u)-[:VIEW {date: '2024-02-10'}]->(p);

MATCH (u:User {id: 5}), (p:Product {id: 6})
CREATE (u)-[:VIEW {date: '2024-02-28'}]->(p);

MATCH (u:User {id: 1}), (p:Product {id: 2})
CREATE (u)-[:VIEW {date: '2024-03-01'}]->(p);

MATCH (u:User {id: 2}), (p:Product {id: 3})
CREATE (u)-[:VIEW {date: '2024-03-05'}]->(p);

// ========================================
// 5. CREATE [:SIMILAR] RELATIONSHIPS
// ========================================
// Laptops tương tự nhau
MATCH (p1:Product {id: 1}), (p2:Product {id: 6})
CREATE (p1)-[:SIMILAR {similarity: 0.85}]-(p2);

// Phones tương tự nhau
MATCH (p1:Product {id: 2}), (p2:Product {id: 3})
CREATE (p1)-[:SIMILAR {similarity: 0.90}]-(p2);

// Headphones tương tự nhau
MATCH (p1:Product {id: 5}), (p2:Product {id: 7})
CREATE (p1)-[:SIMILAR {similarity: 0.75}]-(p2);

// Tablets và laptops có tương đồng
MATCH (p1:Product {id: 4}), (p2:Product {id: 1})
CREATE (p1)-[:SIMILAR {similarity: 0.60}]-(p2);

MATCH (p1:Product {id: 4}), (p2:Product {id: 6})
CREATE (p1)-[:SIMILAR {similarity: 0.65}]-(p2);

// Accessories tương tự
MATCH (p1:Product {id: 9}), (p2:Product {id: 10})
CREATE (p1)-[:SIMILAR {similarity: 0.70}]-(p2);

// ========================================
// DONE! Verify data
// ========================================
