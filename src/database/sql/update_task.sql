UPDATE tasks
SET name = %s, description = %s
WHERE id = %s AND user_id = %s
RETURNING id, name, description, created_at
