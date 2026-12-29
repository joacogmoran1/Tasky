SELECT id, name, mail, session_id
FROM users
WHERE session_id = %s
