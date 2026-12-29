SELECT id, name, mail, password, session_id
FROM users
WHERE mail = %s
