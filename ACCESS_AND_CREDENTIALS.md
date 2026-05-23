# EECS GO Platform - Access & Credentials

## 🌐 Quick Access Links

| Service | URL | Status |
|---------|-----|--------|
| **Backend API** | http://localhost:3413 | ✅ Running |
| **API Documentation (Swagger)** | http://localhost:3413/docs | ✅ Running |
| **Frontend Application** | http://localhost:3414 | ✅ Running |
| **Database Admin (Adminer)** | http://localhost:3415 | ✅ Running |
| **Prometheus Metrics** | http://localhost:3416 | ✅ Running |
| **Grafana Dashboards** | http://localhost:3417 | ✅ Running |

---

## 🔑 Credentials

### Database
```
Host: eecs-postgres (internal) or localhost:3411 (external)
Database: eecs_db
Username: eecs_admin
Password: SecurePass123!
```

### Grafana
```
URL: http://localhost:3417
Username: admin
Password: admin123
```

### Adminer (Database Web UI)
```
URL: http://localhost:3415
Server: eecs-postgres
Database: eecs_db
Username: eecs_admin
Password: SecurePass123!
```

---

## 📍 Port Mapping

```
Host → Container

3411 → PostgreSQL:5432
3413 → FastAPI:8000
3414 → React:3000
3415 → Adminer:8080
3416 → Prometheus:9090
3417 → Grafana:3000
```

---

## 🔍 API Endpoints

### Health & Status
```
GET /health                    - Service health check
GET /readiness                 - Service readiness status
GET /docs                      - Swagger UI API documentation
GET /redoc                     - ReDoc API documentation
GET /openapi.json              - OpenAPI schema (JSON)
```

### Certificates (v1)
```
GET    /api/v1/certificates                    - List all certificates
POST   /api/v1/certificates                    - Create new certificate
GET    /api/v1/certificates/{certificate_id}  - Get certificate details
PUT    /api/v1/certificates/{certificate_id}  - Update certificate
DELETE /api/v1/certificates/{certificate_id}  - Delete certificate
```

### Production Devices (v1)
```
GET    /api/v1/devices           - List all devices
POST   /api/v1/devices           - Register new device
GET    /api/v1/devices/{id}      - Get device details
PUT    /api/v1/devices/{id}      - Update device
DELETE /api/v1/devices/{id}      - Delete device
```

### Accounts (v1)
```
GET    /api/v1/accounts          - List accounts
POST   /api/v1/accounts          - Create account
GET    /api/v1/accounts/{id}     - Get account details
PUT    /api/v1/accounts/{id}     - Update account
DELETE /api/v1/accounts/{id}     - Delete account
```

### Transfers (v1)
```
GET    /api/v1/transfers          - List transfers
POST   /api/v1/transfers          - Create transfer
GET    /api/v1/transfers/{id}     - Get transfer details
```

### Hub Communication (v1)
```
POST   /api/v1/hub/send           - Send to Hub
POST   /api/v1/hub/receive        - Receive from Hub
GET    /api/v1/hub/status         - Hub status
```

---

## 🧪 Example API Calls

### Test Backend Health
```bash
curl -s http://localhost:3413/health | jq .
```

### List Certificates
```bash
curl -s http://localhost:3413/api/v1/certificates | jq .
```

### Create a Certificate
```bash
curl -X POST http://localhost:3413/api/v1/certificates \
  -H "Content-Type: application/json" \
  -d '{
    "issuer_code": "REGISTRY1",
    "sequence_number": 1001,
    "energy_source_code": "SOLAR",
    "technology_code": "PHOTOVOLTAIC",
    "energy_medium_code": "ELEC",
    "production_device_id": "550e8400-e29b-41d4-a716-446655440000",
    "capacity_kw": 100.0,
    "output_mwh": 500.0,
    "generation_start_date": "2024-01-01",
    "generation_end_date": "2024-12-31",
    "account_holder_id": "550e8400-e29b-41d4-a716-446655440001"
  }' | jq .
```

### List Devices
```bash
curl -s http://localhost:3413/api/v1/devices | jq .
```

### Register a Device
```bash
curl -X POST http://localhost:3413/api/v1/devices \
  -H "Content-Type: application/json" \
  -d '{
    "device_code": "DEVICE001",
    "device_name": "Solar Farm Alpha",
    "capacity_kw": 100.0,
    "energy_source_code": "SOLAR",
    "technology_code": "PHOTOVOLTAIC",
    "country_code": "DE",
    "commissioned_date": "2020-01-15",
    "owner_id": "550e8400-e29b-41d4-a716-446655440001"
  }' | jq .
```

---

## 🗄️ Database Access Methods

### Via Docker Container
```bash
# Interactive psql terminal
docker exec -it eecs-postgres psql -U eecs_admin -d eecs_db

# Single command
docker exec eecs-postgres psql -U eecs_admin -d eecs_db -c "SELECT * FROM certificates LIMIT 5;"
```

### Via Adminer Web UI
1. Open: http://localhost:3415
2. Fill in:
   - Server: `eecs-postgres`
   - Username: `eecs_admin`
   - Password: `SecurePass123!`
   - Database: `eecs_db`
3. Click Login

### Via Command Line (from host)
```bash
# First, ensure PostgreSQL client is installed
# On Ubuntu/Debian: sudo apt-get install postgresql-client

psql -h localhost -p 3411 -U eecs_admin -d eecs_db
```

---

## 📊 Monitoring & Observability

### Prometheus
- **URL**: http://localhost:3416
- **Metrics**: Collects system metrics every 15 seconds
- **Query Example**: `docker_stats` or `rate(requests_total[5m])`

### Grafana
- **URL**: http://localhost:3417
- **Credentials**: admin / admin123
- **Pre-configured datasource**: Prometheus at http://eecs-prometheus:9090

### View Metrics
```bash
# Prometheus metrics endpoint
curl http://localhost:3416/metrics

# Query Prometheus
curl 'http://localhost:3416/api/v1/query?query=up'
```

---

## 📝 Key Files & Locations

| Item | Location |
|------|----------|
| Docker Compose Config | `/root/go/eecs-platform/docker-compose.yml` |
| Environment Variables | `/root/go/eecs-platform/.env` |
| Backend Code | `/root/go/eecs-platform/backend/app/` |
| Frontend Code | `/root/go/eecs-platform/frontend/src/` |
| XSD Schemas | `/root/go/eecs-platform/backend/xsd/` |
| Database Init SQL | `/root/go/eecs-platform/backend/docker-entrypoint-initdb.d/` |
| Nginx Config | `/etc/nginx/sites-enabled/go.mapcure.com` |

---

## 🚀 Docker Commands Reference

```bash
# Navigate to platform
cd /root/go/eecs-platform

# View container status
docker compose ps

# View all logs
docker compose logs -f

# View specific service logs
docker compose logs -f eecs-backend
docker compose logs -f eecs-postgres
docker compose logs -f eecs-frontend

# Stop all services
docker compose down

# Start all services
docker compose up -d

# Restart specific service
docker compose restart eecs-backend

# Execute command in container
docker exec eecs-backend python -c "print('hello')"
docker exec eecs-postgres psql -U eecs_admin -c "SELECT 1;"

# View container resource usage
docker stats
docker stats eecs-backend

# Enter container shell
docker exec -it eecs-backend /bin/bash
docker exec -it eecs-postgres /bin/sh
```

---

## 🔐 Environment Variables

Edit `/root/go/eecs-platform/.env`:

```
# Database
POSTGRES_DB=eecs_db
POSTGRES_USER=eecs_admin
POSTGRES_PASSWORD=SecurePass123!

# API
SECRET_KEY=your-super-secret-key-change-in-production
LOG_LEVEL=INFO

# Monitoring
GRAFANA_PASSWORD=admin123

# Environment
ENVIRONMENT=production

# Optional Services
REDIS_ENABLED=false
```

---

## 🔒 Security Considerations

### ⚠️ For Production Use:

1. **Change all passwords**:
   ```bash
   # Edit .env and docker-compose.yml
   - POSTGRES_PASSWORD
   - SECRET_KEY
   - GRAFANA_PASSWORD
   ```

2. **Enable SSL/TLS**:
   ```bash
   # Update nginx config to use SSL certificates
   sudo certbot certonly --standalone -d go.mapcure.com
   # Update /etc/nginx/sites-enabled/go.mapcure.com
   ```

3. **Restrict CORS**:
   ```python
   # In backend/app/main.py, change from:
   allow_origins=["*"]
   # To:
   allow_origins=["https://go.mapcure.com"]
   ```

4. **Set up firewall**:
   ```bash
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   sudo ufw allow 3411/tcp  # Only if needed from remote
   ```

5. **Enable backups**:
   ```bash
   # Automated daily backup
   docker exec eecs-postgres pg_dump -U eecs_admin -d eecs_db | \
     gzip > /backups/eecs_$(date +\%Y\%m\%d).sql.gz
   ```

---

## 📞 Troubleshooting

### Service Not Responding
```bash
# Check if running
docker compose ps

# Check logs
docker compose logs eecs-backend | tail -50

# Restart service
docker compose restart eecs-backend
```

### Database Connection Error
```bash
# Check database health
docker compose logs eecs-postgres | tail -30

# Test connection
docker exec eecs-postgres psql -U eecs_admin -c "SELECT 1;"
```

### Port Already in Use
```bash
# Find what's using the port
lsof -i :3413

# Kill the process
kill -9 <PID>
```

### Frontend Not Loading
```bash
# Check frontend logs
docker compose logs eecs-frontend | tail -30

# Check if npm modules are installed
docker exec eecs-frontend ls -la /app/node_modules | head -20
```

---

## 📚 Documentation

For more detailed information, see:

1. **[DEPLOYMENT_SUCCESS.md](./DEPLOYMENT_SUCCESS.md)** - Deployment overview
2. **[DEPLOYMENT_VERIFICATION.md](./DEPLOYMENT_VERIFICATION.md)** - Technical details
3. **[QUICK_OPERATIONS.md](./QUICK_OPERATIONS.md)** - Operations guide
4. **[COMPREHENSIVE_EECS_PLATFORM_ANALYSIS.md](../COMPREHENSIVE_EECS_PLATFORM_ANALYSIS.md)** - Regulatory info

---

## 🎯 Next Steps

1. **Verify connectivity**: Test all endpoints with provided curl commands
2. **Create test certificates**: Use POST /api/v1/certificates endpoint
3. **Set up monitoring**: Configure Grafana dashboards in web UI
4. **Plan integration**: Design certificate workflow for your use case
5. **Security hardening**: Follow production checklist before live deployment

---

**Ready to use!** All services are running and accessible. Start with the API documentation at http://localhost:3413/docs

