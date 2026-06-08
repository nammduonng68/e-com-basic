-- ============================================
-- Complete Seed Data - Correct Mapping from models.py
-- ============================================
-- This script creates data that exactly matches Django models structure
-- All field names and types are verified against product-service/core/models.py

-- ============================================
-- CLEAR EXISTING DATA (Run this first)
-- ============================================
TRUNCATE TABLE core_automotive CASCADE;
TRUNCATE TABLE core_healthcare CASCADE;
TRUNCATE TABLE core_sports CASCADE;
TRUNCATE TABLE core_toys CASCADE;
TRUNCATE TABLE core_groceries CASCADE;
TRUNCATE TABLE core_cosmetics CASCADE;
TRUNCATE TABLE core_furniture CASCADE;
TRUNCATE TABLE core_fashion CASCADE;
TRUNCATE TABLE core_electronics CASCADE;
TRUNCATE TABLE core_book CASCADE;
TRUNCATE TABLE core_product CASCADE;
TRUNCATE TABLE core_category CASCADE;

-- ============================================
-- CATEGORIES
-- ============================================
-- Model: Category(name, description)

INSERT INTO core_category (name, description) VALUES
('Electronics', 'Electronic devices, computers, phones, and gadgets'),
('Clothing', 'Fashion, apparel, shoes, and accessories'),
('Books', 'Books, magazines, and educational materials'),
('Home & Kitchen', 'Home appliances, kitchen tools, and furniture'),
('Sports & Outdoors', 'Sports equipment, outdoor gear, and fitness products'),
('Beauty & Personal Care', 'Cosmetics, skincare, and personal care products'),
('Toys & Games', 'Toys, board games, and entertainment'),
('Food & Beverages', 'Gourmet food, snacks, and beverages'),
('Automotive', 'Car parts, accessories, and automotive products'),
('Health & Wellness', 'Healthcare products, supplements, and medical supplies');

-- ============================================
-- PRODUCTS - ELECTRONICS
-- ============================================
-- Model: Product(name, price, stock, category, description, image_url, specifications, is_deleted, created_at, updated_at)
-- Extended: Electronics(product, brand, warranty_months, model_number)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Dell XPS 15 Laptop', 25000000.00, 15, (SELECT id FROM core_category WHERE name='Electronics'), 
 'High-performance laptop with 15.6" 4K display, Intel i7-13700H, 16GB RAM, 512GB SSD', 
 NULL, 
 '{"processor": "Intel i7-13700H", "ram": "16GB", "storage": "512GB SSD", "screen": "15.6 inch 4K"}', 
 false, NOW(), NOW()),

('iPhone 15 Pro', 28000000.00, 20, (SELECT id FROM core_category WHERE name='Electronics'), 
 'Latest iPhone with A17 Pro chip, 256GB storage, titanium design', 
 NULL, 
 '{"chip": "A17 Pro", "storage": "256GB", "camera": "48MP Pro"}', 
 false, NOW(), NOW()),

('Samsung Galaxy S24', 22000000.00, 25, (SELECT id FROM core_category WHERE name='Electronics'), 
 'Flagship Android phone with 200MP camera, 12GB RAM', 
 NULL, 
 '{"ram": "12GB", "storage": "256GB", "camera": "200MP"}', 
 false, NOW(), NOW()),

('Sony WH-1000XM5', 8500000.00, 30, (SELECT id FROM core_category WHERE name='Electronics'), 
 'Premium noise-cancelling headphones with 30-hour battery', 
 NULL, 
 '{"type": "Over-ear", "battery": "30 hours", "features": "ANC"}', 
 false, NOW(), NOW()),

('iPad Air', 15000000.00, 18, (SELECT id FROM core_category WHERE name='Electronics'), 
 'Apple M1 chip, 10.9" Liquid Retina display, 64GB', 
 NULL, 
 '{"chip": "M1", "storage": "64GB", "screen": "10.9 inch"}', 
 false, NOW(), NOW());

-- Insert into core_electronics
INSERT INTO core_electronics (product_id, brand, warranty_months, model_number)
SELECT id, 
    CASE 
        WHEN name LIKE '%Dell%' THEN 'Dell'
        WHEN name LIKE '%iPhone%' OR name LIKE '%iPad%' THEN 'Apple'
        WHEN name LIKE '%Samsung%' THEN 'Samsung'
        WHEN name LIKE '%Sony%' THEN 'Sony'
        ELSE 'Generic'
    END,
    12,
    'MODEL-' || LPAD(id::text, 6, '0')
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Electronics');

-- ============================================
-- PRODUCTS - CLOTHING (Fashion)
-- ============================================
-- Extended: Fashion(product, size, color, material)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Cotton T-Shirt', 250000.00, 100, (SELECT id FROM core_category WHERE name='Clothing'), 
 'Comfortable 100% cotton t-shirt, available in multiple colors', 
 NULL, 
 '{"material": "100% Cotton", "care": "Machine washable"}', 
 false, NOW(), NOW()),

('Levi''s 501 Jeans', 1200000.00, 60, (SELECT id FROM core_category WHERE name='Clothing'), 
 'Classic straight fit jeans, durable denim', 
 NULL, 
 '{"fit": "Straight", "material": "Denim"}', 
 false, NOW(), NOW()),

('Nike Running Shoes', 2500000.00, 45, (SELECT id FROM core_category WHERE name='Clothing'), 
 'Lightweight running shoes with Air cushioning', 
 NULL, 
 '{"type": "Running", "technology": "Air cushioning"}', 
 false, NOW(), NOW()),

('Winter Jacket', 3500000.00, 30, (SELECT id FROM core_category WHERE name='Clothing'), 
 'Warm winter jacket with down insulation', 
 NULL, 
 '{"insulation": "Down", "waterproof": true}', 
 false, NOW(), NOW());

-- Insert into core_fashion
INSERT INTO core_fashion (product_id, size, color, material)
SELECT id, 
    'M',
    'Multiple',
    COALESCE((specifications->>'material')::text, 'Mixed')
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Clothing');

-- ============================================
-- PRODUCTS - BOOKS
-- ============================================
-- Extended: Book(product, author, publisher, isbn, publication_date)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Clean Code', 450000.00, 50, (SELECT id FROM core_category WHERE name='Books'), 
 'A handbook of agile software craftsmanship by Robert C. Martin', 
 NULL, 
 '{"pages": 464, "language": "English", "format": "Paperback"}', 
 false, NOW(), NOW()),

('The Pragmatic Programmer', 480000.00, 40, (SELECT id FROM core_category WHERE name='Books'), 
 'Your journey to mastery, 20th anniversary edition', 
 NULL, 
 '{"pages": 352, "language": "English", "format": "Paperback"}', 
 false, NOW(), NOW()),

('Design Patterns', 550000.00, 35, (SELECT id FROM core_category WHERE name='Books'), 
 'Elements of reusable object-oriented software', 
 NULL, 
 '{"pages": 395, "language": "English", "format": "Hardcover"}', 
 false, NOW(), NOW());

-- Insert into core_book
INSERT INTO core_book (product_id, author, publisher, isbn, publication_date)
VALUES
((SELECT id FROM core_product WHERE name='Clean Code'), 'Robert C. Martin', 'Prentice Hall', '978-0132350884', '2008-08-01'),
((SELECT id FROM core_product WHERE name='The Pragmatic Programmer'), 'David Thomas, Andrew Hunt', 'Addison-Wesley', '978-0135957059', '2019-09-13'),
((SELECT id FROM core_product WHERE name='Design Patterns'), 'Gang of Four', 'Addison-Wesley', '978-0201633610', '1994-10-31');

-- ============================================
-- PRODUCTS - HOME & KITCHEN (Furniture)
-- ============================================
-- Extended: Furniture(product, material, dimensions, weight)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Coffee Maker', 2500000.00, 40, (SELECT id FROM core_category WHERE name='Home & Kitchen'), 
 'Automatic coffee maker with programmable timer', 
 NULL, 
 '{"capacity": "12 cups", "features": "Programmable"}', 
 false, NOW(), NOW()),

('Air Fryer', 3200000.00, 35, (SELECT id FROM core_category WHERE name='Home & Kitchen'), 
 'Large capacity air fryer, 5.5L, healthy cooking', 
 NULL, 
 '{"capacity": "5.5L", "power": "1800W"}', 
 false, NOW(), NOW()),

('Dining Table', 8500000.00, 15, (SELECT id FROM core_category WHERE name='Home & Kitchen'), 
 'Solid wood dining table, seats 6 people', 
 NULL, 
 '{"seats": 6, "wood_type": "Oak"}', 
 false, NOW(), NOW());

-- Insert into core_furniture
INSERT INTO core_furniture (product_id, material, dimensions, weight)
SELECT id,
    CASE 
        WHEN name LIKE '%Table%' THEN 'Solid Oak Wood'
        ELSE 'Stainless Steel/Plastic'
    END,
    CASE 
        WHEN name LIKE '%Table%' THEN '180x90x75 cm'
        ELSE '35x30x40 cm'
    END,
    CASE 
        WHEN name LIKE '%Table%' THEN 45.0
        ELSE 5.5
    END
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Home & Kitchen');

-- ============================================
-- PRODUCTS - SPORTS & OUTDOORS
-- ============================================
-- Extended: Sports(product, sport_type, brand)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Yoga Mat', 450000.00, 80, (SELECT id FROM core_category WHERE name='Sports & Outdoors'), 
 'Non-slip yoga mat, 6mm thick, eco-friendly', 
 NULL, 
 '{"thickness": "6mm", "material": "TPE"}', 
 false, NOW(), NOW()),

('Dumbbell Set', 3500000.00, 25, (SELECT id FROM core_category WHERE name='Sports & Outdoors'), 
 'Adjustable dumbbell set, 5-25kg per dumbbell', 
 NULL, 
 '{"weight_range": "5-25kg", "adjustable": true}', 
 false, NOW(), NOW()),

('Camping Tent', 4500000.00, 20, (SELECT id FROM core_category WHERE name='Sports & Outdoors'), 
 'Waterproof 4-person camping tent', 
 NULL, 
 '{"capacity": "4 person", "waterproof": true}', 
 false, NOW(), NOW());

-- Insert into core_sports
INSERT INTO core_sports (product_id, sport_type, brand)
SELECT id,
    CASE 
        WHEN name LIKE '%Yoga%' THEN 'Yoga'
        WHEN name LIKE '%Dumbbell%' THEN 'Fitness'
        WHEN name LIKE '%Tent%' THEN 'Camping'
        ELSE 'General'
    END,
    'Premium Sports'
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Sports & Outdoors');

-- ============================================
-- PRODUCTS - BEAUTY & PERSONAL CARE (Cosmetics)
-- ============================================
-- Extended: Cosmetics(product, brand, skin_type, volume)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Vitamin C Serum', 850000.00, 100, (SELECT id FROM core_category WHERE name='Beauty & Personal Care'), 
 'Anti-aging serum with 20% vitamin C', 
 NULL, 
 '{"concentration": "20%", "ingredients": "Vitamin C, Hyaluronic Acid"}', 
 false, NOW(), NOW()),

('Face Moisturizer', 650000.00, 120, (SELECT id FROM core_category WHERE name='Beauty & Personal Care'), 
 'Deep hydration moisturizer for all skin types', 
 NULL, 
 '{"type": "Moisturizer", "spf": "SPF 30"}', 
 false, NOW(), NOW()),

('Shampoo & Conditioner Set', 380000.00, 90, (SELECT id FROM core_category WHERE name='Beauty & Personal Care'), 
 'Nourishing shampoo and conditioner set', 
 NULL, 
 '{"hair_type": "All types", "sulfate_free": true}', 
 false, NOW(), NOW());

-- Insert into core_cosmetics
INSERT INTO core_cosmetics (product_id, brand, skin_type, volume)
SELECT id,
    'Premium Beauty',
    'All Skin Types',
    CASE 
        WHEN name LIKE '%Serum%' THEN '30ml'
        WHEN name LIKE '%Moisturizer%' THEN '50ml'
        WHEN name LIKE '%Shampoo%' THEN '500ml'
        ELSE '50ml'
    END
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Beauty & Personal Care');

-- ============================================
-- PRODUCTS - TOYS & GAMES
-- ============================================
-- Extended: Toys(product, age_group, material, brand)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('LEGO Building Set', 2500000.00, 50, (SELECT id FROM core_category WHERE name='Toys & Games'), 
 'Creative building set with 1000+ pieces', 
 NULL, 
 '{"pieces": 1000, "theme": "City"}', 
 false, NOW(), NOW()),

('Board Game Collection', 850000.00, 60, (SELECT id FROM core_category WHERE name='Toys & Games'), 
 'Classic board games collection for family fun', 
 NULL, 
 '{"games": 5, "players": "2-6"}', 
 false, NOW(), NOW()),

('Remote Control Car', 1200000.00, 40, (SELECT id FROM core_category WHERE name='Toys & Games'), 
 'High-speed RC car with rechargeable battery', 
 NULL, 
 '{"scale": "1:16", "speed": "30 km/h"}', 
 false, NOW(), NOW());

-- Insert into core_toys
INSERT INTO core_toys (product_id, age_group, material, brand)
SELECT id,
    CASE 
        WHEN name LIKE '%LEGO%' THEN '6+'
        WHEN name LIKE '%Board Game%' THEN '8+'
        WHEN name LIKE '%RC%' OR name LIKE '%Remote%' THEN '10+'
        ELSE '3+'
    END,
    CASE 
        WHEN name LIKE '%LEGO%' THEN 'ABS Plastic'
        WHEN name LIKE '%Board%' THEN 'Cardboard/Plastic'
        ELSE 'Plastic/Metal'
    END,
    CASE 
        WHEN name LIKE '%LEGO%' THEN 'LEGO'
        ELSE 'Generic Toys'
    END
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Toys & Games');

-- ============================================
-- PRODUCTS - FOOD & BEVERAGES (Groceries)
-- ============================================
-- Extended: Groceries(product, expiration_date, origin, organic)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Organic Coffee Beans', 450000.00, 100, (SELECT id FROM core_category WHERE name='Food & Beverages'), 
 'Premium Arabica coffee beans, 1kg', 
 NULL, 
 '{"roast": "Medium", "origin": "Colombia"}', 
 false, NOW(), NOW()),

('Green Tea', 280000.00, 150, (SELECT id FROM core_category WHERE name='Food & Beverages'), 
 'Japanese matcha green tea powder, 100g', 
 NULL, 
 '{"type": "Matcha", "grade": "Ceremonial"}', 
 false, NOW(), NOW()),

('Dark Chocolate', 180000.00, 200, (SELECT id FROM core_category WHERE name='Food & Beverages'), 
 'Premium dark chocolate, 85% cacao', 
 NULL, 
 '{"cacao": "85%", "weight": "100g"}', 
 false, NOW(), NOW());

-- Insert into core_groceries
INSERT INTO core_groceries (product_id, expiration_date, origin, organic)
SELECT id,
    CURRENT_DATE + INTERVAL '1 year',
    CASE 
        WHEN name LIKE '%Coffee%' THEN 'Colombia'
        WHEN name LIKE '%Tea%' THEN 'Japan'
        WHEN name LIKE '%Chocolate%' THEN 'Belgium'
        ELSE 'Vietnam'
    END,
    name LIKE '%Organic%'
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Food & Beverages');

-- ============================================
-- PRODUCTS - AUTOMOTIVE
-- ============================================
-- Extended: Automotive(product, vehicle_type, brand, warranty_months)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Engine Oil 5W-30', 350000.00, 120, (SELECT id FROM core_category WHERE name='Automotive'), 
 'Synthetic engine oil, 4L bottle', 
 NULL, 
 '{"viscosity": "5W-30", "volume": "4L", "type": "Synthetic"}', 
 false, NOW(), NOW()),

('Car Battery', 2500000.00, 30, (SELECT id FROM core_category WHERE name='Automotive'), 
 'Maintenance-free car battery, 12V 60Ah', 
 NULL, 
 '{"voltage": "12V", "capacity": "60Ah"}', 
 false, NOW(), NOW()),

('Brake Pads', 850000.00, 80, (SELECT id FROM core_category WHERE name='Automotive'), 
 'High-performance brake pads, front set', 
 NULL, 
 '{"position": "Front", "material": "Ceramic"}', 
 false, NOW(), NOW());

-- Insert into core_automotive
INSERT INTO core_automotive (product_id, vehicle_type, brand, warranty_months)
SELECT id,
    'Universal',
    CASE 
        WHEN name LIKE '%Oil%' THEN 'Castrol'
        WHEN name LIKE '%Battery%' THEN 'Varta'
        WHEN name LIKE '%Brake%' THEN 'Bosch'
        ELSE 'Generic Auto'
    END,
    CASE 
        WHEN name LIKE '%Battery%' THEN 24
        WHEN name LIKE '%Brake%' THEN 12
        ELSE 6
    END
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Automotive');

-- ============================================
-- PRODUCTS - HEALTH & WELLNESS (Healthcare)
-- ============================================
-- Extended: Healthcare(product, usage_instructions, brand, certification)

INSERT INTO core_product (name, price, stock, category_id, description, image_url, specifications, is_deleted, created_at, updated_at) VALUES
('Multivitamin Tablets', 450000.00, 150, (SELECT id FROM core_category WHERE name='Health & Wellness'), 
 'Daily multivitamin supplement, 60 tablets', 
 NULL, 
 '{"quantity": 60, "dosage": "1 tablet daily"}', 
 false, NOW(), NOW()),

('Blood Pressure Monitor', 1800000.00, 40, (SELECT id FROM core_category WHERE name='Health & Wellness'), 
 'Digital blood pressure monitor with memory', 
 NULL, 
 '{"type": "Digital", "memory": "90 readings"}', 
 false, NOW(), NOW()),

('First Aid Kit', 650000.00, 70, (SELECT id FROM core_category WHERE name='Health & Wellness'), 
 'Complete first aid kit for home and travel', 
 NULL, 
 '{"items": 100, "case": "Portable"}', 
 false, NOW(), NOW());

-- Insert into core_healthcare
INSERT INTO core_healthcare (product_id, usage_instructions, brand, certification)
SELECT id,
    CASE 
        WHEN name LIKE '%Vitamin%' THEN 'Take 1 tablet daily with food. Consult healthcare professional before use.'
        WHEN name LIKE '%Monitor%' THEN 'Follow device instructions. Measure at same time daily for consistency.'
        WHEN name LIKE '%First Aid%' THEN 'Keep in accessible location. Check expiration dates regularly.'
        ELSE 'Follow product instructions. Consult healthcare professional if needed.'
    END,
    CASE 
        WHEN name LIKE '%Vitamin%' THEN 'Nature Made'
        WHEN name LIKE '%Monitor%' THEN 'Omron'
        ELSE 'MedSupply'
    END,
    'FDA Approved'
FROM core_product 
WHERE category_id = (SELECT id FROM core_category WHERE name='Health & Wellness');

-- ============================================
-- VERIFICATION
-- ============================================

SELECT '========================================' as separator;
SELECT 'DATABASE SEEDING COMPLETED' as status;
SELECT '========================================' as separator;

SELECT 'Categories:' as info, COUNT(*)::text as count FROM core_category;
SELECT 'Products:' as info, COUNT(*)::text as count FROM core_product;

SELECT '========================================' as separator;
SELECT 'Extended Tables:' as info;
SELECT '========================================' as separator;

SELECT 'core_book' as table_name, COUNT(*)::text as count FROM core_book
UNION ALL SELECT 'core_electronics', COUNT(*)::text FROM core_electronics
UNION ALL SELECT 'core_fashion', COUNT(*)::text FROM core_fashion
UNION ALL SELECT 'core_furniture', COUNT(*)::text FROM core_furniture
UNION ALL SELECT 'core_sports', COUNT(*)::text FROM core_sports
UNION ALL SELECT 'core_cosmetics', COUNT(*)::text FROM core_cosmetics
UNION ALL SELECT 'core_toys', COUNT(*)::text FROM core_toys
UNION ALL SELECT 'core_groceries', COUNT(*)::text FROM core_groceries
UNION ALL SELECT 'core_automotive', COUNT(*)::text FROM core_automotive
UNION ALL SELECT 'core_healthcare', COUNT(*)::text FROM core_healthcare;

SELECT '========================================' as separator;
SELECT 'Products by Category:' as info;
SELECT '========================================' as separator;

SELECT 
    c.name as category,
    COUNT(p.id) as products
FROM core_category c
LEFT JOIN core_product p ON c.id = p.category_id
GROUP BY c.name
ORDER BY c.name;

SELECT '========================================' as separator;
SELECT 'ALL DATA LOADED SUCCESSFULLY!' as status;
SELECT '========================================' as separator;
