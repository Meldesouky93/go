# EECS Platform - Port Allocation

| Service | Port | Container | Description |
|---------|------|-----------|-------------|
| PostgreSQL | 3411 | eecs-postgres | Database server |
| Redis | 3412 | eecs-redis | Cache & message queue |
| FastAPI Backend | 3413 | eecs-backend | REST API server |
| React Frontend | 3414 | eecs-frontend | Web application |
| Nginx Reverse Proxy | 3415 | eecs-nginx | HTTP proxy |
| Nginx HTTPS | 3416 | eecs-nginx | HTTPS proxy (reserved) |
| Adminer | 3417 | eecs-adminer | Database management UI |
| Redis Commander | 3418 | eecs-redis-commander | Redis management UI |
| Prometheus | 3419 | eecs-prometheus | Metrics collection |
| Grafana | 3420 | eecs-grafana | Monitoring dashboards |

## Service Access

### Docker Containers
- **Frontend**: http://localhost:3414
- **Backend API**: http://localhost:3413
- **Database UI**: http://localhost:3417 (admin:admin)
- **Redis UI**: http://localhost:3418
- **Metrics**: http://localhost:3419
- **Dashboards**: http://localhost:3420 (admin:admin)

### Via Domain (after nginx setup)
- **Application**: http://go.mapcure.com
- **API**: http://go.mapcure.com/api/v1/...
