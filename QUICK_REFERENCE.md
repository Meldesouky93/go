# ⚡ EECS Platform - Quick Deployment Reference

## 🎯 Status: READY FOR DEPLOYMENT

**Last Updated:** April 27, 2026  
**Configuration:** Docker-Only (No Host Services)  
**Domain:** go.mapcure.com  
**Port Range:** 3411-3422  

---

## 📦 What's Included

✅ **PostgreSQL 15** (Port 3411)  
✅ **FastAPI Backend** (Port 3413)  
✅ **React Frontend** (Port 3414)  
✅ **Adminer DB UI** (Port 3415)  
✅ **Prometheus Metrics** (Port 3416)  
✅ **Grafana Dashboards** (Port 3417)  
✅ **XSD Schemas** (3 files - v71, v71, v80)  
✅ **Nginx Config** (Host system - /etc/nginx/sites-enabled/go.mapcure.com)  

❌ **Redis Cache** (Skipped - reduce VPS load)  
❌ **Nginx Container** (Using host system nginx)  

---

## 🚀 ONE-COMMAND DEPLOYMENT

```bash
cd /root/go/eecs-platform
docker-compose up -d
```

**Then verify:**
```bash
docker-compose ps
curl http://localhost:3413/health
```

---

## 🌐 Access Points

| URL | Purpose | Direct Access |
|-----|---------|---|
| **go.mapcure.com** | Main App | Via Host Nginx |
| **go.mapcure.com/api/** | API Endpoints | Via Host Nginx → 3413 |
| **go.mapcure.com/admin/db** | Database Admin | Via Host Nginx → 3415 |
| **go.mapcure.com/admin/metrics** | Prometheus | Via Host Nginx → 3416 |
| **go.mapcure.com/admin/dashboards** | Grafana | Via Host Nginx → 3417 |
| localhost:3411 | PostgreSQL | Direct (Docker) |
| localhost:3413 | FastAPI | Direct (Docker) |
| localhost:3414 | React | Direct (Docker) |
| localhost:3415 | Adminer | Direct (Docker) |
| localhost:3416 | Prometheus | Direct (Docker) |
| localhost:3417 | Grafana | Direct (Docker) |

---

## 📊 Port Allocation

```
3411 → PostgreSQL
3412 → RESERVED (future caching)
3413 → FastAPI API
3414 → React Frontend
3415 → Adminer (DB UI)
3416 → Prometheus (Metrics)
3417 → Grafana (Dashboards)
3418-3422 → RESERVED (expansion)
```

---

## 🔐 Credentials

| Service | Username | Password | Note |
|---------|----------|----------|------|
| PostgreSQL | eecs_admin | SecurePass123! | Change before production |
| Grafana | admin | admin123 | Change before production |
| API | - | JWT Token | Generated per login |

---

## 📁 Key Directories

```
/root/go/eecs-platform/
├── docker-compose.yml              ← Updated (Redis/Nginx removed)
├── DOCKER_DEPLOYMENT_GUIDE.md      ← Full deployment guide
├── backend/
│   ├── app/                        ← Python application code
│   ├── xsd/                        ← XSD schema files
│   │   ├── answerv71.xsd
│   │   ├── exportenv71.xsd
│   │   └── exportenv80.xsd
│   └── Dockerfile
├── frontend/
│   ├── src/
│   ├── public/
│   └── Dockerfile
├── postgres/
│   ├── init.sql
│   └── schema.sql
└── prometheus/
    └── prometheus.yml
```

**Nginx Config:**
```
/etc/nginx/sites-enabled/go.mapcure.com ← Host system
```

---

## 🔧 Common Tasks

### Start All Services
```bash
cd /root/go/eecs-platform
docker-compose up -d
```

### Check Status
```bash
docker-compose ps
```

### View Logs
```bash
docker-compose logs -f backend       # API logs
docker-compose logs -f frontend      # React logs
docker-compose logs -f postgres      # Database logs
```

### Access Database
```bash
docker exec -it eecs-postgres psql -U eecs_admin -d eecs_db
```

### Restart a Service
```bash
docker-compose restart backend      # Restart API
docker-compose restart frontend     # Restart React
```

### Stop Everything
```bash
docker-compose down
```

### Full Rebuild
```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

---

## ✅ Pre-Launch Checklist

- [ ] Ports 3411-3417 are available (`ss -lnt | grep 341`)
- [ ] Docker daemon is running (`docker ps`)
- [ ] Docker Compose is installed (`docker-compose version`)
- [ ] XSD files copied to backend/xsd/ (3 files present)
- [ ] Nginx config exists at /etc/nginx/sites-enabled/go.mapcure.com
- [ ] .env file created with secure passwords
- [ ] PostgreSQL init scripts are in postgres/
- [ ] Backend Dockerfile exists
- [ ] Frontend Dockerfile exists
- [ ] All volumes defined (postgres_data, prometheus_data, grafana_storage)

---

## 📊 Network Architecture

```
Client Browser
     ↓ (HTTPS)
Nginx (Host: 80/443)
     ├→ localhost:3414 (React Frontend)
     ├→ localhost:3413 (FastAPI API)
     ├→ localhost:3415 (Adminer DB)
     ├→ localhost:3416 (Prometheus)
     └→ localhost:3417 (Grafana)
          ↓
     eecs_network (Docker bridge)
          ↓
     ├→ eecs-frontend:3000
     ├→ eecs-backend:8000 → eecs-postgres:5432
     ├→ eecs-adminer:8080
     ├→ eecs-prometheus:9090
     └→ eecs-grafana:3000
```

---

## 🐳 Docker Images Used

- `postgres:15-alpine` (17 MB)
- `python:3.11-slim` (FastAPI - custom build)
- `node:18-alpine` (React - custom build)
- `adminer:latest` (10 MB)
- `prom/prometheus:latest` (180 MB)
- `grafana/grafana:latest` (200 MB)

**Total Size:** ~600 MB (approximate)

---

## 🚨 IMPORTANT - Before Production

1. **Update .env Passwords:**
   - [ ] POSTGRES_PASSWORD → Strong password
   - [ ] GRAFANA_PASSWORD → Strong password
   - [ ] SECRET_KEY → `openssl rand -hex 32`

2. **Enable HTTPS:**
   - [ ] Uncomment SSL block in nginx config
   - [ ] Install SSL certificate (Let's Encrypt)
   - [ ] Set certificate paths in /etc/nginx/sites-enabled/go.mapcure.com

3. **Security Hardening:**
   - [ ] Enable firewall rules (block direct port access)
   - [ ] Set up .htpasswd for admin endpoints
   - [ ] Review Rate Limiting settings
   - [ ] Enable CORS properly
   - [ ] Set up backup strategy

4. **Monitoring:**
   - [ ] Configure Grafana alerts
   - [ ] Set up Prometheus retention
   - [ ] Enable application logging
   - [ ] Set up log rotation

5. **Testing:**
   - [ ] Test all API endpoints
   - [ ] Verify XSD validation
   - [ ] Test certificate transfers
   - [ ] Verify database persistence
   - [ ] Load testing (5000+ certificates)

---

## 🎯 XSD File Reference

| File | Version | Purpose | Size |
|------|---------|---------|------|
| answerv71.xsd | v7.1 | AIB Hub Response Schema | 2.5 KB |
| exportenv71.xsd | v7.1 | Certificate Export | 9.9 KB |
| exportenv80.xsd | v8.0 | Latest Certificate Export | 21.9 KB |

**Location in Container:** `/app/xsd/`  
**Used for:** XML message validation during transfer

---

## 📞 Support

**Documentation:** See [DOCKER_DEPLOYMENT_GUIDE.md](./DOCKER_DEPLOYMENT_GUIDE.md)  
**Analysis:** See [../COMPREHENSIVE_EECS_PLATFORM_ANALYSIS.md](../COMPREHENSIVE_EECS_PLATFORM_ANALYSIS.md)  
**Nginx Config:** `/etc/nginx/sites-enabled/go.mapcure.com`  

---

**Version:** 1.0  
**Status:** ✅ Ready for Deployment  
**Last Updated:** April 27, 2026  
**Ready to Launch:** YES ✅
