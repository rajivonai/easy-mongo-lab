// Seed data for easy-mongo-lab
// Run against: mongodb://mongo1:27017/lab?replicaSet=rs0

const db = db.getSiblingDB('lab');

// ── Users ────────────────────────────────────────────────────────────────────
print('Seeding users...');
const users = [];
const statuses = ['active', 'inactive', 'pending'];
for (let i = 1; i <= 10000; i++) {
  users.push({
    _id: i,
    name: `User ${i}`,
    email: `user${i}@example.com`,
    status: statuses[i % 3],
    region: ['us-east', 'us-west', 'eu', 'apac'][i % 4],
    created_at: new Date(Date.now() - Math.random() * 365 * 24 * 3600 * 1000),
    tags: i % 5 === 0 ? ['premium'] : [],
  });
}
db.users.drop();
db.users.insertMany(users, { ordered: false });
db.users.createIndex({ email: 1 }, { unique: true });
db.users.createIndex({ status: 1, region: 1 });
db.users.createIndex({ created_at: -1 });

// ── Products ─────────────────────────────────────────────────────────────────
print('Seeding products...');
const categories = ['electronics', 'clothing', 'food', 'books', 'home'];
const products = [];
for (let i = 1; i <= 1000; i++) {
  products.push({
    _id: i,
    name: `Product ${i}`,
    category: categories[i % 5],
    price: Math.round((Math.random() * 200 + 5) * 100) / 100,
    stock: Math.floor(Math.random() * 500),
    active: i % 10 !== 0,
  });
}
db.products.drop();
db.products.insertMany(products, { ordered: false });
db.products.createIndex({ category: 1, price: 1 });

// ── Orders ───────────────────────────────────────────────────────────────────
print('Seeding orders...');
const orderStatuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled'];
const orders = [];
for (let i = 1; i <= 50000; i++) {
  const itemCount = Math.floor(Math.random() * 4) + 1;
  const items = [];
  let total = 0;
  for (let j = 0; j < itemCount; j++) {
    const qty = Math.floor(Math.random() * 3) + 1;
    const price = Math.round((Math.random() * 150 + 5) * 100) / 100;
    items.push({ product_id: Math.floor(Math.random() * 1000) + 1, qty, price });
    total += qty * price;
  }
  orders.push({
    user_id: Math.floor(Math.random() * 10000) + 1,
    status: orderStatuses[i % 5],
    items,
    total: Math.round(total * 100) / 100,
    created_at: new Date(Date.now() - Math.random() * 180 * 24 * 3600 * 1000),
    shipped_at: i % 3 === 0 ? new Date() : null,
  });
}
db.orders.drop();
db.orders.insertMany(orders, { ordered: false });
db.orders.createIndex({ user_id: 1, created_at: -1 });
db.orders.createIndex({ status: 1, created_at: -1 });
db.orders.createIndex({ created_at: -1 });

print('Seed complete: 10k users, 1k products, 50k orders');
print('Connection string: mongodb://localhost:27017/lab?replicaSet=rs0');
