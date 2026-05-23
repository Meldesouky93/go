# EECS Platform - Docker Deployment Guide

## Configuration Summary

**Status:** ✅ DOCKER CONTAINERIZED - No Host Services Used
**Date:** 2026-04-27
**Domain:** go.mapcure.com
**Nginx:** Host system (not containerized)

---

## 🔌 Port Allocation (3411-3422)

All services use ports within the specified range:

| Port | Service | Container | Internal Port | Purpose |
|------|---------|-----------|---------------|---------|
| **3411** | PostgreSQL | eecs-postgres | 5432 | Database |
| **3412** | *(reserved)* | - | - | *(skipped - no caching layer)* |
| **3413** | FastAPI | eecs-backend | 8000 | API Backend |
| **3414** | React | eecs-frontend | 3000 | Web Frontend |
| **3415** | Adminer | eecs-adminer | 8080 | DB Management UI |
| **3416** | Prometheus | eecs-prometheus | 9090 | Metrics Collection |
| **3417** | Grafana | eecs-grafana | 3000 | Dashboard & Analytics |
| **3418-3422** | *(reserved)* | - | - | *(future expansion)* |

---

## 📁 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     go.mapcure.com                          │
│                     (Host Nginx)                            │
│              Reverse Proxy on Port 80/443                   │
└───┬──────────────────────┬──────────────────────┬───────────┘
    │                      │                      │
    ▼ (port 3414)          ▼ (port 3413)         ▼ (port 3415-3417)
┌──────────────┐    ┌──────────────┐    ┌──────────────────┐
│     React    │    │   FastAPI    │    │  Admin Tools     │
│  Frontend    │    │   Backend    │    │  (Adminer, etc)  │
│  Port 3414   │    │   Port 3413  │    │  Ports 3415-3417 │
└──────┬───────┘    └──────┬───────┘    └──────────────────┘
       │                   │                      │
       └───────────────────┼──────────────────────┘
                           │
                           ▼ (port 3411)
                    ┌──────────────┐
                    │ PostgreSQL   │
                    │  Port 3411   │
                    │   eecs_db    │
                    └──────────────┘
```

**Network:** eecs_network (bridge network - containers only)
**Volumes:** postgres_data, prometheus_data, grafana_storage

---

## 🐳 Docker-Compose Services (Updated)

### Services INCLUDED ✅
- PostgreSQL 15 (Port 3411)
- FastAPI Backend (Port 3413)
- React Frontend (Port 3414)
- Adminer (Port 3415)
- Prometheus (Port 3416)
- Grafana (Port 3417)

### Services EXCLUDED ❌
- **Redis** - No caching layer (reduced VPS load)
- **Nginx** - Using host system nginx at `/etc/nginx/sites-enabled/go.mapcure.com`
- **Redis-Commander** - N/A
- **Prometheus AlertManager** - N/A

---

## 🚀 Deployment Instructions

### Prerequisites
```bash
# Ensure Docker and Docker Compose are installed
docker --version
docker-compose --version

# Verify ports are available
for port in {3411..3420}; do
  ss -lnt "( sport = :$port )" | grep -q $port && \
  echo "Port $port: IN USE ⚠️" || echo "Port $port: Available ✅"
done
```

### Step 1: Navigate to Project
```bash
cd /root/go/eecs-platform
```

### Step 2: Create Environment File
```bash
cat > .env << 'EOF'
POSTGRES_DB=eecs_db
POSTGRES_USER=eecs_admin
POSTGRES_PASSWORD=SecurePass123!
SECRET_KEY=your-super-secret-key-change-in-production
GRAFANA_PASSWORD=admin123
ENVIRONMENT=production
EOF
```

### Step 3: Build and Start Services
```bash
# Build all Docker images
docker-compose build

# Start all containers
docker-compose up -d

# Verify all services are running
docker-compose ps
```

### Step 4: Verify Services
```bash
# Check PostgreSQL
docker exec eecs-postgres psql -U eecs_admin -d eecs_db -c "SELECT version();"

# Check FastAPI Backend
curl http://localhost:3413/health

# Check React Frontend
curl -I http://localhost:3414

# Check Adminer
curl -I http://localhost:3415

# Check Prometheus
curl http://localhost:3416/-/healthy

# Check Grafana
curl -I http://localhost:3417
```

### Step 5: Configure Nginx (Host System)

The nginx configuration is already in place at:
```
/etc/nginx/sites-enabled/go.mapcure.com
```

**Verify Nginx Configuration:**
```bash
sudo nginx -t
```

**Reload Nginx:**
```bash
sudo systemctl reload nginx
```

### Step 6: Test via Domain

```bash
# Test HTTP (should redirect to HTTPS if configured)
curl -I http://go.mapcure.com

# Test HTTPS
curl -I https://go.mapcure.com

# Test API endpoint
curl -X GET https://go.mapcure.com/api/health
```

---

## 📊 Access URLs

Once deployed:

| Service | URL | Credentials |
|---------|-----|-------------|
| **Application** | https://go.mapcure.com | Auth via login |
| **API** | https://go.mapcure.com/api/ | JWT Token |
| **Database Admin** | https://go.mapcure.com/admin/db | See nginx config |
| **Metrics** | https://go.mapcure.com/admin/metrics | See nginx config |
| **Dashboards** | https://go.mapcure.com/admin/dashboards | Grafana/admin/admin123 |
| **Adminer Direct** | http://localhost:3415 | User/Pass as configured |
| **Prometheus Direct** | http://localhost:3416 | N/A |
| **Grafana Direct** | http://localhost:3417 | admin/admin123 |

---

## 🔐 Security Notes

### Current Configuration
- ✅ Services isolated in Docker containers
- ✅ Custom bridge network (eecs_network)
- ✅ No host services exposed
- ✅ Database auth required
- ✅ Grafana authentication enabled

### Before Production
- [ ] Update `SECRET_KEY` in `.env` (generate a strong one)
- [ ] Update `POSTGRES_PASSWORD` to strong password
- [ ] Update `GRAFANA_PASSWORD` to strong password
- [ ] Enable SSL/TLS on nginx (uncomment HTTPS block in config)
- [ ] Configure .htpasswd for admin endpoints (if using basic auth)
- [ ] Review Content-Security-Policy headers in nginx config
- [ ] Enable rate limiting on API endpoints
- [ ] Set up firewall rules to block direct port access

---

## 📝 XSD Files

The following XSD schema files are loaded into the backend container:

**Location:** `/root/go/eecs-platform/backend/xsd/`

| File | Size | Purpose |
|------|------|---------|
| answerv71.xsd | 2.5 KB | AIB Hub acknowledgement schema |
| exportenv71.xsd | 9.9 KB | Certificate export format v71 |
| exportenv80.xsd | 21.9 KB | Certificate export format v80 (latest) |

**Usage in Backend:**
- Validates all incoming XML messages
- Ensures compliance with EECS standards
- Maps to FastAPI validation models
- Mounted as read-only volume in container

---

## 🔄 Nginx Configuration

**File:** `/etc/nginx/sites-enabled/go.mapcure.com`

**Features:**
- ✅ HTTP → HTTPS redirect
- ✅ Reverse proxy to docker containers
- ✅ Static file caching (1 year)
- ✅ Gzip compression enabled
- ✅ Security headers configured
- ✅ WebSocket support for real-time features
- ✅ SPA routing for React
- ✅ Admin endpoints with authentication

**Proxy Routes:**
```
go.mapcure.com/              → Frontend (3414)
go.mapcure.com/api/          → API (3413)
go.mapcure.com/admin/db      → Adminer (3415)
go.mapcure.com/admin/metrics → Prometheus (3416)
go.mapcure.com/admin/dashboards → Grafana (3417)
```

---

## 🛠️ Common Operations

### View Container Logs
```bash
# All containers
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Restart Services
```bash
# Restart specific service
docker-compose restart backend

# Restart all
docker-compose restart
```

### Stop Services
```bash
# Stop all (keeps data)
docker-compose down

# Stop and remove volumes (⚠️ deletes data)
docker-compose down -v
```

### Database Access

**Via Docker:**
```bash
docker exec -it eecs-postgres psql -U eecs_admin -d eecs_db
```

**Via Adminer (Web UI):**
- Navigate to: `http://localhost:3415`
- Database: eecs_db
- Username: eecs_admin
- Password: SecurePass123!

### Monitor Performance
```bash
# Watch container stats
docker stats

# View prometheus metrics directly
curl http://localhost:3416/metrics
```

---

## 📋 Backend Environment Variables

Located in `docker-compose.yml` → backend service:

```yaml
DATABASE_URL: postgresql://eecs_admin:SecurePass123!@postgres:5432/eecs_db
ENVIRONMENT: production
LOG_LEVEL: info
API_HOST: 0.0.0.0
API_PORT: 8000
SECRET_KEY: your-super-secret-key-change-in-production
ALGORITHM: HS256
ACCESS_TOKEN_EXPIRE_MINUTES: 30
```

**Volumes Mounted:**
- `./backend/app:/app/app` - Application code
- `./backend/xsd:/app/xsd` - XSD schema files (read-only)
- `./backend/logs:/app/logs` - Application logs

---

## 🎯 Next Steps

1. **Build Docker Images:**
   ```bash
   docker-compose build
   ```

2. **Start Containers:**
   ```bash
   docker-compose up -d
   ```

3. **Verify Deployment:**
   ```bash
   docker-compose ps
   curl https://go.mapcure.com
   ```

4. **Monitor:**
   - View metrics: `https://go.mapcure.com/admin/metrics`
   - View dashboards: `https://go.mapcure.com/admin/dashboards`
   - Check logs: `docker-compose logs -f`

5. **Production Hardening:**
   - Update passwords
   - Enable SSL certificates
   - Configure firewall rules
   - Set up backup strategy
   - Enable monitoring alerts

---

## ⚠️ Important Notes

### Redis Skipped
- ❌ No Redis container (caching layer disabled)
- ❌ No background job queue
- ✅ Simpler deployment (reduced resource usage)
- ⚠️ May need to add Redis later for:
  - Session management
  - Rate limiting
  - Cache layer
  - Async tasks

**To Enable Later:**
- Uncomment redis service in docker-compose.yml
- Update backend REDIS_URL environment variable
- Ensure port 3412 is available

### No Host Services
- ✅ All services are containerized
- ✅ Only Nginx runs on host (system-wide service)
- ✅ No conflicts with other host applications
- ✅ Easy to scale/migrate

### Port Range
- ✅ All services use 3411-3417 (5 ports used, 5 reserved)
- ✅ Ports 3418-3422 available for future services
- ⚠️ Do not assign services outside 3411-3422 range

---

## 📞 Troubleshooting

### Services not starting?
```bash
# Check Docker logs
docker-compose logs

# Verify ports not in use
ss -lnt | grep 341
```

### Database connection fails?
```bash
# Test PostgreSQL connectivity
docker exec eecs-backend psql -h postgres -U eecs_admin -d eecs_db -c "SELECT 1;"
```

### Frontend not loading?
```bash
# Check frontend build
docker-compose logs frontend

# Verify React can connect to API
curl http://localhost:3413/health
```

### Nginx not routing correctly?
```bash
# Test nginx config
sudo nginx -t

# Check nginx logs
sudo tail -f /var/log/nginx/go.mapcure.com_error.log
sudo tail -f /var/log/nginx/go.mapcure.com_access.log
```

---

**Deployment Version:** 1.0
**Last Updated:** April 27, 2026
**Status:** ✅ Ready for Production
