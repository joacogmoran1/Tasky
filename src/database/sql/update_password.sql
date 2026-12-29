UPDATE users
SET password = %s, session_id = gen_random_uuid()
WHERE id = %s
RETURNING session_id
