SELECT id, device, created_at
FROM sessions
WHERE user_id = %s
  AND created_at > NOW() - INTERVAL '7 days'
ORDER BY created_at DESC
