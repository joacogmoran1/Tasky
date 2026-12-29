INSERT INTO tasks (user_id, name, description)
VALUES (%s, %s, %s)
RETURNING id, name, description, created_at
