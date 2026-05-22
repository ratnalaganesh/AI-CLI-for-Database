-- Sample SQL queries for testing the AI-powered Database CLI
-- These queries demonstrate various SQL patterns and can be used for testing

-- Basic SELECT queries
SELECT * FROM users LIMIT 10;

SELECT id, name, email, created_at 
FROM users 
WHERE created_at > '2024-01-01' 
ORDER BY created_at DESC 
LIMIT 20;

-- JOIN queries
SELECT u.name, u.email, p.title, p.content
FROM users u
JOIN posts p ON u.id = p.user_id
WHERE p.created_at > '2024-01-01'
ORDER BY p.created_at DESC;

-- Aggregation queries
SELECT 
    DATE(created_at) as date,
    COUNT(*) as total_users,
    COUNT(CASE WHEN status = 'active' THEN 1 END) as active_users
FROM users 
WHERE created_at >= '2024-01-01'
GROUP BY DATE(created_at)
ORDER BY date;

-- Subquery example
SELECT name, email, 
    (SELECT COUNT(*) FROM posts WHERE user_id = users.id) as post_count
FROM users 
WHERE created_at > '2024-01-01'
ORDER BY post_count DESC;

-- Complex query with multiple JOINs
SELECT 
    u.name as user_name,
    c.name as category_name,
    p.title,
    p.created_at,
    COUNT(l.id) as like_count
FROM users u
JOIN posts p ON u.id = p.user_id
JOIN categories c ON p.category_id = c.id
LEFT JOIN likes l ON p.id = l.post_id
WHERE p.created_at > '2024-01-01'
GROUP BY u.id, c.id, p.id
HAVING like_count > 5
ORDER BY like_count DESC;

-- Window function example
SELECT 
    name,
    email,
    created_at,
    ROW_NUMBER() OVER (PARTITION BY DATE(created_at) ORDER BY created_at) as daily_rank
FROM users 
WHERE created_at >= '2024-01-01'
ORDER BY created_at;

-- CTE (Common Table Expression) example
WITH user_stats AS (
    SELECT 
        user_id,
        COUNT(*) as post_count,
        AVG(LENGTH(content)) as avg_content_length
    FROM posts 
    WHERE created_at > '2024-01-01'
    GROUP BY user_id
)
SELECT 
    u.name,
    u.email,
    us.post_count,
    us.avg_content_length
FROM users u
JOIN user_stats us ON u.id = us.user_id
WHERE us.post_count > 5
ORDER BY us.post_count DESC; 