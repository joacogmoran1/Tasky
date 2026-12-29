DELETE FROM sessions
WHERE created_at <= NOW() - INTERVAL '7 days'
