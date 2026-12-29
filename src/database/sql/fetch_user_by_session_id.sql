SELECT users.id, users.name, users.mail, sessions.id AS session_id
FROM sessions
JOIN users ON users.id = sessions.user_id
WHERE sessions.id = %s
  AND sessions.created_at > NOW() - INTERVAL '7 days'
