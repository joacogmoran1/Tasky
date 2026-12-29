SELECT id, name, description, created_at
FROM tasks
WHERE user_id = %s
ORDER BY created_at DESC
