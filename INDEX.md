# EECS Platform - Complete Project Index

## 📚 Documentation (Start Here!)

1. **[DEPLOYMENT_SUMMARY.md](DEPLOYMENT_SUMMARY.md)** ⭐ START HERE
   - Overview of entire project
   - Quick start instructions
   - Service details
   - Deployment checklist

2. **[README.md](README.md)** - Comprehensive Guide
   - Detailed setup instructions
   - API documentation
   - Service descriptions
   - Database schema
   - Configuration reference

3. **[DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)** - Deployment Steps
   - Pre-deployment requirements
   - Step-by-step deployment
   - Post-deployment tasks
   - Troubleshooting guide

4. **[PORTS.md](PORTS.md)** - Port Reference
   - All service ports (3411-3420)
   - Access URLs
   - Service descriptions

5. **[../COMPREHENSIVE_EECS_PLATFORM_ANALYSIS.md](../COMPREHENSIVE_EECS_PLATFORM_ANALYSIS.md)** - Full Analysis
   - EECS requirements
   - Technology stack rationale
   - Database design
   - Compliance requirements

## 🚀 Quick Start

```bash
# 1. Navigate to project
cd /root/go/eecs-platform

# 2. Setup environment
cp .env.example .env

# 3. Deploy everything
./setup.sh

# Services will start on ports 3411-3420
# Access at: http://go.mapcure.com or http://localhost:3414
```

## 📁 Project Structure

### Backend (FastAPI)
```
backend/
├── Dockerfile                 # Python 3.11 image
├── requirements.txt          # Dependencies
├── app/
│   ├── main.py              # FastAPI app
│   ├── core/                # Configuration
│   ├── models/              # Database models
│   ├── schemas/             # Request/response schemas
│   ├── api/                 # API endpoints
│   └── services/            # Business logic
└── xsd/                     # Certificate schemas
    ├── exportenv80.xsd
    ├── exportenv71.xsd
    └── answerv71.xsd
```

### Frontend (React)
```
frontend/
├── Dockerfile               # Node.js image
├── package.json            # Dependencies
└── src/
    ├── App.jsx             # Main component
    ├── components/         # Reusable components
    ├── pages/              # Page components
    ├── api/                # API calls
    └── services/           # Business logic
```

### Infrastructure
```
docker-compose.yml          # 10 services orchestration
nginx/
├── nginx.conf              # Main config
└── conf.d/                 # Site configs
postgres/
├── init.sql               # Initialization
└── schema.sql             # Database schema
prometheus/
└── prometheus.yml         # Monitoring config
```

### Scripts
```
setup.sh                    # One-command deployment
docker-compose.sh           # Service management CLI
.env.example               # Configuration template
```

## 🐳 Docker Services (Ports 3411-3420)

| # | Service | Port | Purpose |
|---|---------|------|---------|
| 1 | PostgreSQL | 3411 | Database |
| 2 | Redis | 3412 | Cache/Queue |
| 3 | FastAPI | 3413 | Backend API |
| 4 | React | 3414 | Frontend |
| 5 | Nginx | 3415 | Reverse Proxy |
| 6 | Nginx HTTPS | 3416 | SSL Proxy |
| 7 | Adminer | 3417 | DB UI |
| 8 | Redis Cmdr | 3418 | Cache UI |
| 9 | Prometheus | 3419 | Metrics |
| 10 | Grafana | 3420 | Dashboards |

## 🛠️ Key Files

| File | Purpose |
|------|---------|
| `docker-compose.yml` | Service orchestration |
| `backend/app/main.py` | FastAPI entry point |
| `backend/app/models/eecs.py` | Database models |
| `backend/app/api/*.py` | API endpoints |
| `frontend/src/App.jsx` | React entry point |
| `nginx/conf.d/go.mapcure.com.conf` | Web server config |
| `postgres/schema.sql` | Database schema |
| `/etc/nginx/sites-enabled/go.mapcure.com` | System nginx config |

## 📊 API Endpoints

```
Health:
GET  /health               - Health check
GET  /readiness            - Readiness check
GET  /docs                 - API documentation

Certificates:
GET    /api/v1/certificates
POST   /api/v1/certificates
GET    /api/v1/certificates/{id}
DELETE /api/v1/certificates/{id}

Accounts:
GET    /api/v1/accounts
POST   /api/v1/accounts
GET    /api/v1/accounts/{id}
PUT    /api/v1/accounts/{id}

Devices:
GET    /api/v1/devices
POST   /api/v1/devices
GET    /api/v1/devices/{id}
PUT    /api/v1/devices/{id}

Transfers:
GET    /api/v1/transfers
POST   /api/v1/transfers
GET    /api/v1/transfers/{id}
PUT    /api/v1/transfers/{id}/status

Hub:
GET    /api/v1/hub/status
POST   /api/v1/hub/transfer-request
POST   /api/v1/hub/acknowledge
POST   /api/v1/hub/validate-xml
```

## 🔐 Default Credentials

| Service | Username | Password |
|---------|----------|----------|
| PostgreSQL | eecs_admin | SecurePass123! |
| Redis | - | RedisPass123! |
| Grafana | admin | admin |

⚠️ **Change all passwords in production!**

## 📝 Configuration

Copy and edit `.env`:
```bash
cp .env.example .env
nano .env
```

Key variables:
- `POSTGRES_PASSWORD` - Database password
- `REDIS_PASSWORD` - Cache password
- `SECRET_KEY` - API signing key
- `REGISTRY_CODE` - Your registry ID (e.g., "GO")
- `COUNTRY_CODE` - Country code (e.g., "GR")

## 🚀 Deployment Steps

1. **Clone/Setup**
   ```bash
   cd /root/go/eecs-platform
   cp .env.example .env
   ```

2. **Build & Start**
   ```bash
   ./setup.sh
   ```

3. **Verify**
   ```bash
   curl http://localhost:3413/health
   docker-compose ps
   ```

4. **Access**
   - Frontend: http://go.mapcure.com
   - API: http://go.mapcure.com/api/v1/docs
   - Adminer: http://localhost:3417
   - Grafana: http://localhost:3420

## 📦 Requirements

- Docker 20.10+
- Docker Compose 2.0+
- Nginx
- 8GB RAM minimum
- 50GB disk space
- Linux kernel 4.15+

## 🆘 Troubleshooting

```bash
# View logs
docker-compose logs -f backend

# Check services
docker-compose ps

# Restart service
docker-compose restart backend

# Database shell
docker-compose exec postgres psql -U eecs_admin -d eecs_db

# Redis shell
docker-compose exec redis redis-cli -a RedisPass123!
```

## 📞 Support

- **API Docs**: http://localhost:3413/docs
- **Database UI**: http://localhost:3417
- **Monitoring**: http://localhost:3420
- **Logs**: `docker-compose logs -f [service]`

## ✅ Features Implemented

✅ Complete EECS certificate management system  
✅ Multi-domain support (EU countries)  
✅ Immutable certificate records  
✅ Full audit trail  
✅ XSD schema validation  
✅ AIB Hub integration ready  
✅ Rate limiting & security  
✅ Real-time monitoring  
✅ Database backups  
✅ API documentation  
✅ Web dashboard  
✅ Docker containerization  
✅ Nginx reverse proxy  
✅ PostgreSQL database  
✅ Redis caching  

## 📄 Files Generated

**Backend**: 25+ Python files  
**Frontend**: 10+ React components  
**Database**: Complete schema  
**Configuration**: Docker, Nginx, Prometheus  
**Documentation**: 5 comprehensive guides  
**Scripts**: Deployment automation  

## 🎯 Next Steps

1. Review DEPLOYMENT_SUMMARY.md
2. Copy .env.example to .env
3. Customize configuration
4. Run ./setup.sh
5. Access http://go.mapcure.com
6. Create test data
7. Monitor dashboards
8. Configure backups

## 📚 Additional Resources

- EECS Official: https://www.aib-net.org
- EU Directive: 2018/2001
- XSD Schemas: `/root/go/eecs-platform/backend/xsd/`
- Regulations: `/root/go/files/`

---

**EECS Platform v1.0.0**  
**Status**: Ready for Deployment ✅  
**Created**: April 27, 2026  
