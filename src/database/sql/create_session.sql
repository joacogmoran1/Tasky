INSERT INTO sessions (user_id, device)
VALUES (%s, %s)
RETURNING id
