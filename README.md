# EECS Certificate Platform - Complete Setup Guide

## Quick Start

```bash
cd /root/go/eecs-platform

# Copy environment file
cp .env.example .env

# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Access services
# Frontend: http://localhost:3414
# API: http://localhost:3413
# Admin DB: http://localhost:3417
```

## Services Architecture

### All services run in Docker containers on ports 3411-3420

```
┌─────────────────────────────────────────────────────────┐
│                   EECS Platform                         │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Frontend (React)        Backend (FastAPI)              │
│  Port 3414              Port 3413                       │
│  ├─ Dashboard           ├─ Certificate API             │
│  ├─ Certificates        ├─ Transfer API                │
│  ├─ Devices             ├─ Account API                 │
│  ├─ Accounts            ├─ Device API                  │
│  └─ Transfers           ├─ Hub Integration             │
│                         └─ Authentication              │
│                                                          │
│  ┌─────────────────────────────────────────────────┐   │
│  │          Data & Cache Layer                     │   │
│  ├─────────────────────────────────────────────────┤   │
│  │ PostgreSQL (3411) │ Redis (3412)                │   │
│  │ • Certificates    │ • Message Queue             │   │
│  │ • Devices         │ • Cache Layer               │   │
│  │ • Accounts        │ • Rate Limiting             │   │
│  │ • Transfers       │ • Session Store             │   │
│  │ • Audit Log       │                             │   │
│  └─────────────────────────────────────────────────┘   │
│                                                          │
│  ┌─────────────────────────────────────────────────┐   │
│  │     Monitoring & Management Tools               │   │
│  ├─────────────────────────────────────────────────┤   │
│  │ • Adminer (3417) - Database UI                 │   │
│  │ • Redis Commander (3418) - Cache UI            │   │
│  │ • Prometheus (3419) - Metrics                  │   │
│  │ • Grafana (3420) - Dashboards                  │   │
│  └─────────────────────────────────────────────────┘   │
│                                                          │
│  ┌─────────────────────────────────────────────────┐   │
│  │           External Access (Nginx)               │   │
│  ├─────────────────────────────────────────────────┤   │
│  │ Port 3415 (HTTP) / 3416 (HTTPS)                │   │
│  │ Domain: go.mapcure.com                         │   │
│  │ • Reverse proxy to frontend & backend          │   │
│  │ • Rate limiting & security headers             │   │
│  │ • SSL/TLS termination (optional)               │   │
│  └─────────────────────────────────────────────────┘   │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## Detailed Service Information

### 1. PostgreSQL Database (Port 3411)
- **Host**: localhost:3411
- **User**: eecs_admin
- **Password**: SecurePass123!
- **Database**: eecs_db
- **Features**:
  - Immutable certificate storage
  - Full audit trail
  - UUID support with pgcrypto
  - JSONB metadata storage

**Access**:
```bash
# Via Docker
docker-compose exec postgres psql -U eecs_admin -d eecs_db

# Via Adminer (http://localhost:3417)
# Server: postgres
# Username: eecs_admin
# Password: SecurePass123!
```

### 2. Redis Cache & Queue (Port 3412)
- **Host**: localhost:3412
- **Password**: RedisPass123!
- **Features**:
  - Message queue for transfers
  - Session caching
  - Rate limiting
  - Real-time notifications

**Access**:
```bash
# Via Docker
docker-compose exec redis redis-cli -a RedisPass123!

# Via Redis Commander (http://localhost:3418)
```

### 3. FastAPI Backend (Port 3413)
- **URL**: http://localhost:3413
- **Docs**: http://localhost:3413/docs (Swagger)
- **Features**:
  - RESTful API for all operations
  - XSD schema validation for XML
  - JWT authentication
  - Comprehensive audit logging

**API Endpoints**:
```
GET  /                           - Root endpoint
GET  /health                     - Health check
GET  /readiness                  - Readiness check

# Certificates
GET    /api/v1/certificates              - List certificates
POST   /api/v1/certificates              - Create certificate
GET    /api/v1/certificates/{id}         - Get certificate
DELETE /api/v1/certificates/{id}         - Cancel certificate

# Accounts
GET    /api/v1/accounts                  - List accounts
POST   /api/v1/accounts                  - Create account
GET    /api/v1/accounts/{id}             - Get account
PUT    /api/v1/accounts/{id}             - Update account

# Devices
GET    /api/v1/devices                   - List devices
POST   /api/v1/devices                   - Register device
GET    /api/v1/devices/{id}              - Get device
PUT    /api/v1/devices/{id}              - Update device

# Transfers
GET    /api/v1/transfers                 - List transfers
POST   /api/v1/transfers                 - Create transfer
GET    /api/v1/transfers/{id}            - Get transfer
PUT    /api/v1/transfers/{id}/status     - Update status

# Hub Integration
GET    /api/v1/hub/status                - Hub connection status
POST   /api/v1/hub/transfer-request      - Send transfer
POST   /api/v1/hub/acknowledge           - Send acknowledgement
POST   /api/v1/hub/validate-xml          - Validate XML
```

### 4. React Frontend (Port 3414)
- **URL**: http://localhost:3414
- **Features**:
  - Dashboard with system metrics
  - Certificate management
  - Device registration
  - Transfer tracking
  - Real-time status updates

**Pages**:
- Dashboard - System overview
- Certificates - Certificate listing & management
- Devices - Production device registry
- Accounts - Account holder management
- Transfers - Certificate transfer tracking

### 5. Nginx Reverse Proxy (Port 3415)
- **HTTP**: http://localhost:3415
- **HTTPS**: https://localhost:3416 (if configured)
- **Features**:
  - Rate limiting
  - Security headers
  - Static file caching
  - SPA routing

### 6. Adminer (Port 3417)
- **URL**: http://localhost:3417
- **Access**: eecs_admin / SecurePass123!
- **Features**:
  - Database exploration
  - SQL execution
  - Data export/import

### 7. Redis Commander (Port 3418)
- **URL**: http://localhost:3418
- **Features**:
  - Redis key inspection
  - Memory monitoring
  - Command execution

### 8. Prometheus (Port 3419)
- **URL**: http://localhost:3419
- **Features**:
  - Metrics collection
  - Time-series database
  - Alerting rules

### 9. Grafana (Port 3420)
- **URL**: http://localhost:3420
- **Username**: admin
- **Password**: admin (configurable)
- **Features**:
  - Performance dashboards
  - Real-time monitoring
  - Custom alerts

## System Nginx Configuration

The nginx config for go.mapcure.com has been created at:
```
/etc/nginx/sites-enabled/go.mapcure.com
```

### Test and Reload
```bash
# Test nginx configuration
sudo nginx -t

# Reload nginx
sudo systemctl reload nginx

# Check status
sudo systemctl status nginx
```

### Access via Domain
```
Frontend: http://go.mapcure.com
API: http://go.mapcure.com/api/v1/...
Health: http://go.mapcure.com/health
```

## Docker Commands Reference

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f [service]
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres

# Access service shells
docker-compose exec postgres psql -U eecs_admin -d eecs_db
docker-compose exec redis redis-cli -a RedisPass123!
docker-compose exec backend bash

# Rebuild services
docker-compose build
docker-compose build backend

# Remove all data (WARNING: destroys database)
docker-compose down -v

# Execute commands in services
docker-compose exec backend python -m pip list
docker-compose exec frontend npm list

# Scale services (if configured)
docker-compose up -d --scale backend=2
```

## Database Schema

### Key Tables
1. **certificates** - Immutable certificate records (append-only)
2. **production_devices** - Registered generation devices
3. **account_holders** - Certificate account holders
4. **certificate_transfers** - Transfer audit trail
5. **transfer_messages** - Hub communication records
6. **audit_log** - Complete activity log
7. **users** - Platform user accounts

### Important Features
- **Immutability**: Certificates cannot be modified, only status changes allowed
- **Audit Trail**: Every transaction recorded with actor, timestamp, and change details
- **Data Integrity**: SHA-256 hashes for certificate verification
- **Timestamps**: All records include created_at and updated_at

## Configuration

### Environment Variables
Copy `.env.example` to `.env` and modify:

```bash
cp .env.example .env
```

Edit these key settings:
- `POSTGRES_PASSWORD` - Database password
- `REDIS_PASSWORD` - Cache password
- `SECRET_KEY` - API signing key
- `ENVIRONMENT` - development/production
- `REGISTRY_CODE` - Your registry identifier
- `COUNTRY_CODE` - ISO country code (GR, DE, etc.)

## Security Considerations

1. **Change default passwords** immediately in production
2. **Enable HTTPS** for production deployments
3. **Restrict API access** via firewall rules
4. **Enable authentication** for all endpoints
5. **Rotate secrets** regularly
6. **Monitor audit logs** for suspicious activity
7. **Backup database** regularly

## Troubleshooting

### Services not starting
```bash
docker-compose logs -f
```

### Database connection failed
```bash
# Check if postgres is running
docker-compose ps

# Check logs
docker-compose logs postgres

# Restart postgres
docker-compose restart postgres
```

### Frontend not accessible
```bash
# Check nginx config
sudo nginx -t

# Check frontend logs
docker-compose logs frontend

# Verify port binding
netstat -tuln | grep 3414
```

### API not responding
```bash
# Check backend logs
docker-compose logs backend

# Verify API health
curl http://localhost:3413/health

# Check database connection
curl http://localhost:3413/readiness
```

## Production Deployment

For production, consider:

1. **Use environment-specific docker-compose files**:
   - `docker-compose.prod.yml`
   - Reduced logging
   - Performance optimizations

2. **Enable SSL/TLS**:
   - Generate certificates
   - Configure nginx for HTTPS
   - Set secure headers

3. **Database backups**:
   - Automated daily backups
   - Off-site storage
   - Backup testing

4. **Monitoring & Alerts**:
   - Configure Prometheus alerts
   - Setup Grafana dashboards
   - Monitor container health

5. **Load balancing**:
   - Deploy multiple backend instances
   - Setup load balancer
   - Configure session affinity

6. **Security hardening**:
   - Network isolation
   - Firewall rules
   - DDoS protection
   - Rate limiting

## XSD Schema Files

XSD files for XML validation are located in:
```
/root/go/eecs-platform/backend/xsd/
```

- `exportenv80.xsd` - Latest export envelope schema
- `exportenv71.xsd` - Export envelope v71
- `answerv71.xsd` - Acknowledgement schema

These are automatically validated by the API when processing transfers.

## Support & Documentation

- **EECS Rules**: See `/root/go/COMPREHENSIVE_EECS_PLATFORM_ANALYSIS.md`
- **API Docs**: Visit http://localhost:3413/docs (Swagger UI)
- **Database Docs**: Check `postgres/schema.sql`
- **Nginx Docs**: Review `nginx/conf.d/go.mapcure.com.conf`

## Next Steps

1. **Configure domain**: Update DNS to point to your server
2. **Setup SSL certificates**: Use Let's Encrypt or your CA
3. **Configure AIB Hub connection**: Add credentials in `.env`
4. **Setup monitoring alerts**: Configure Grafana notifications
5. **Create backup strategy**: Setup automated backups
6. **Load test**: Simulate 5000+ certificate transfers
7. **Security audit**: Review firewall and access rules
8. **Go live**: Deploy to production environment

---

**EECS Platform v1.0.0** - Ready for deployment! 🚀
