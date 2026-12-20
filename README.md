cat <<'EOF' > README.md
# VinculaUAM (Prototipo / Esqueleto Backend)

Prototipo de API y modelado relacional para conectar proyectos comunitarios con servicio social de la UAM Cuajimalpa, construido como base de arquitectura en ~12 horas (FastAPI + SQLAlchemy async + WebSockets).

> **Estado:** Esqueleto de trabajo / prueba de concepto. No listo para producción sin endurecimiento de seguridad.

## Pendientes técnicos conocidos
- Hash de contraseñas (`bcrypt`/`argon2`), JWT y control de acceso por rol (RBAC/IDOR) en endpoints sensibles.
- Migración de SQLite (`vinculauam.db`) a PostgreSQL y tokens OTP con TTL real en almacén externo (ej. Redis).
- Validación estricta de MIME/tamaño y rutas seguras en `uploads/`, además de `CORS` restringido.
- Sesiones de BD de corta duración por mensaje en WebSockets y eliminación de consultas N+1 en `/chats/{usuario_id}`.
EOF