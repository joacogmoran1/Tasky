INSERT INTO sessions (user_id)
VALUES (%s)
RETURNING id
