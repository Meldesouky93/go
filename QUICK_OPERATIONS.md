# EECS GO Platform - Quick Operations Guide

## Summary

Your EECS Guarantee of Origin platform is **fully deployed and operational** with:
- ✅ 6 Docker containers running on subnet 172.30.0.0/16
- ✅ FastAPI backend on port 3413
- ✅ React frontend on port 3414
- ✅ PostgreSQL database on port 3411
- ✅ Monitoring stack (Prometheus + Grafana)
- ✅ Nginx reverse proxy configured

---

## Quick Access URLs

```
Backend Health:       http://localhost:3413/health
Backend API Docs:     http://localhost:3413/docs
Frontend:             http://localhost:3414
Database Admin:       http://localhost:3415 (adminer)
Prometheus Metrics:   http://localhost:3416
Grafana Dashboards:   http://localhost:3417 (admin/admin123)
```

---

## Essential Commands

### Check Status
```bash
cd /root/go/eecs-platform
docker compose ps                    # Show all containers
docker compose logs -f               # View all logs
docker compose logs -f eecs-backend  # View backend logs
```

### Start/Stop Services
```bash
cd /root/go/eecs-platform
docker compose up -d                 # Start all services
docker compose down                  # Stop all services
docker compose restart               # Restart all services
```

### Database Access
```bash
# Direct database access
docker exec -it eecs-postgres psql -U eecs_admin -d eecs_db

# Run SQL commands directly
docker exec eecs-postgres psql -U eecs_admin -d eecs_db -c "SELECT * FROM certificates;"

# Backup database
docker exec eecs-postgres pg_dump -U eecs_admin -d eecs_db > backup.sql
```

### Backend API Testing
```bash
# Health check
curl http://localhost:3413/health

# List certificates
curl http://localhost:3413/api/v1/certificates

# List production devices
curl http://localhost:3413/api/v1/devices

# Swagger docs
curl http://localhost:3413/docs
```

### Rebuild After Code Changes
```bash
cd /root/go/eecs-platform
docker compose down
docker compose build --no-cache  # Force rebuild
docker compose up -d
```

### View Specific Logs
```bash
# Last 50 lines
docker compose logs --tail=50 eecs-backend

# Follow logs in real-time
docker compose logs -f eecs-backend

# With timestamps
docker compose logs --timestamps eecs-backend
```

---

## Port Reference

| Port | Service | Purpose |
|------|---------|---------|
| 3411 | PostgreSQL | Database |
| 3413 | FastAPI | Backend API |
| 3414 | React | Frontend |
| 3415 | Adminer | DB Admin UI |
| 3416 | Prometheus | Metrics |
| 3417 | Grafana | Dashboards |

---

## Configuration Files

```
Project Root:           /root/go/eecs-platform/
Docker Compose:         /root/go/eecs-platform/docker-compose.yml
Environment Variables:  /root/go/eecs-platform/.env
Backend Source:         /root/go/eecs-platform/backend/app/
Frontend Source:        /root/go/eecs-platform/frontend/src/
XSD Schemas:            /root/go/eecs-platform/backend/xsd/
Nginx Config:           /etc/nginx/sites-enabled/go.mapcure.com
```

---

## Common Troubleshooting

### Containers Won't Start
```bash
# Check logs for errors
docker compose logs eecs-backend | tail -30

# Verify network doesn't conflict
docker network ls | grep eecs

# Rebuild from scratch
docker compose down
docker compose build --no-cache
docker compose up -d
```

### Backend Connection Issues
```bash
# Verify database is healthy
docker compose ps | grep postgres

# Test database connection
docker exec eecs-backend python -c "from app.core.database import SessionLocal; db = SessionLocal(); print('DB OK')"
```

### Database Connection Errors
```bash
# Check PostgreSQL logs
docker compose logs eecs-postgres

# Verify database exists
docker exec eecs-postgres psql -U eecs_admin -l

# Create database if missing
docker exec eecs-postgres createdb -U eecs_admin eecs_db
```

### Port Already in Use
```bash
# Find what's using a port
lsof -i :3413  # Check port 3413
sudo netstat -tlnp | grep 3413

# Kill the process
kill -9 <PID>
```

---

## Environment Variables

Edit `.env` file:
```
POSTGRES_DB=eecs_db
POSTGRES_USER=eecs_admin
POSTGRES_PASSWORD=SecurePass123!
SECRET_KEY=your-super-secret-key
GRAFANA_PASSWORD=admin123
ENVIRONMENT=production
LOG_LEVEL=INFO
REDIS_ENABLED=false
```

---

## Database Schema

### Main Tables
- **certificates** - GO certificates
- **production_devices** - Energy production devices
- **account_holders** - Certificate account holders
- **transfers** - Certificate transfers
- **transfer_messages** - Hub communication messages
- **audit_log** - Compliance audit trail

### View Tables
```bash
docker exec eecs-postgres psql -U eecs_admin -d eecs_db -c "\dt"
```

---

## API Documentation

Full API documentation available at: **http://localhost:3413/docs**

### Example: Create Certificate
```bash
curl -X POST http://localhost:3413/api/v1/certificates \
  -H "Content-Type: application/json" \
  -d '{
    "issuer_code": "REGISTRY1",
    "sequence_number": 1001,
    "energy_source_code": "SOLAR",
    "technology_code": "PHOTOVOLTAIC",
    "energy_medium_code": "ELEC",
    "production_device_id": "uuid-here",
    "capacity_kw": 100.0,
    "output_mwh": 500.0,
    "generation_start_date": "2024-01-01",
    "generation_end_date": "2024-12-31",
    "account_holder_id": "uuid-here"
  }'
```

---

## Monitoring

### Prometheus Endpoints
```
http://localhost:3416/metrics
http://localhost:3416/query
```

### Grafana Setup
1. Visit http://localhost:3417
2. Login: admin / admin123
3. Add Prometheus data source: http://eecs-prometheus:9090
4. Create dashboards for certificates and API metrics

---

## Backup & Recovery

### Database Backup
```bash
# Full backup
docker exec eecs-postgres pg_dump -U eecs_admin -d eecs_db > backup_$(date +%Y%m%d).sql

# With compression
docker exec eecs-postgres pg_dump -U eecs_admin -d eecs_db | gzip > backup_$(date +%Y%m%d).sql.gz
```

### Database Restore
```bash
# From SQL file
docker exec -i eecs-postgres psql -U eecs_admin -d eecs_db < backup.sql

# From compressed file
gunzip < backup.sql.gz | docker exec -i eecs-postgres psql -U eecs_admin -d eecs_db
```

### Container Logs Backup
```bash
mkdir -p /backups/logs
docker compose logs > /backups/logs/all_services_$(date +%Y%m%d_%H%M%S).log
```

---

## Performance Tuning

### Increase Database Connections
Edit `docker-compose.yml`, database section:
```yaml
environment:
  POSTGRES_INITDB_ARGS: "-c max_connections=200"
```

### Increase Backend Workers
Edit `docker-compose.yml`, backend command:
```yaml
command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Enable Database Query Logging
Edit `.env`:
```
SQLALCHEMY_ECHO=true
```

---

## Security Reminders

⚠️ **Before Production Deployment:**

1. [ ] Change SECRET_KEY to a secure random value
2. [ ] Change POSTGRES_PASSWORD to a strong password
3. [ ] Change GRAFANA_PASSWORD
4. [ ] Configure SSL/TLS certificates
5. [ ] Implement authentication & authorization
6. [ ] Set up firewall rules
7. [ ] Enable CORS restrictions (remove allow_origins=["*"])
8. [ ] Configure rate limiting
9. [ ] Set up backup strategy
10. [ ] Enable audit logging

---

## Support & Logs

All logs available in docker output:
```bash
# Real-time monitoring
docker compose logs -f

# Specific timeframe
docker compose logs --since 10m  # Last 10 minutes
docker compose logs --until 5m   # Up to 5 minutes ago
```

---

## File Locations

| File | Location | Purpose |
|------|----------|---------|
| docker-compose.yml | /root/go/eecs-platform/ | Container orchestration |
| .env | /root/go/eecs-platform/ | Environment config |
| main.py | backend/app/ | FastAPI entry point |
| App.js | frontend/src/ | React entry point |
| XSD schemas | backend/xsd/ | XML validation |

---

## Next Steps

1. **Test Certificate Workflows**
   - Create test certificates
   - Verify immutability
   - Test transfers

2. **Configure AIB Hub**
   - Set up certificate transfer endpoints
   - Configure authentication
   - Test Hub communication

3. **Performance Testing**
   - Load test with 5000+ certificates
   - Monitor database performance
   - Optimize queries

4. **Production Hardening**
   - SSL/TLS setup
   - Security audit
   - Backup strategy
   - Monitoring alerts

---

## Quick Ref Commands

```bash
# All in one check
docker compose ps && docker compose logs --tail=5 && curl -s http://localhost:3413/health | jq .

# Rebuild & restart
docker compose down && docker compose build --no-cache && docker compose up -d

# Full database reset
docker compose down -v && docker compose up -d

# Export all data
docker exec eecs-postgres pg_dump -U eecs_admin -d eecs_db | gzip > export_$(date +%Y%m%d).sql.gz
```

---

**Deployment Status**: ✅ OPERATIONAL  
**Last Updated**: 2025-01-15  
**Platform**: EECS Guarantee of Origin v1.0

