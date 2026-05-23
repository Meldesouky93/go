#!/bin/bash
# EECS Platform - Docker Compose Helper Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "\n${BLUE}═══════════════════════════════════════${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Commands
case "${1:-help}" in
    up)
        print_header "Starting EECS Platform"
        docker-compose up -d
        print_success "All services started"
        print_info "Frontend: http://go.mapcure.com (localhost:3414)"
        print_info "API: http://localhost:3413"
        print_info "Adminer: http://localhost:3417"
        print_info "Redis Commander: http://localhost:3418"
        print_info "Prometheus: http://localhost:3419"
        print_info "Grafana: http://localhost:3420"
        ;;
    down)
        print_header "Stopping EECS Platform"
        docker-compose down
        print_success "All services stopped"
        ;;
    logs)
        docker-compose logs -f "${2:-backend}"
        ;;
    ps)
        print_header "Running Services"
        docker-compose ps
        ;;
    build)
        print_header "Building Docker Images"
        docker-compose build
        print_success "Build complete"
        ;;
    restart)
        print_header "Restarting Services"
        docker-compose restart "${2:-}"
        print_success "Services restarted"
        ;;
    db-shell)
        print_header "PostgreSQL Shell"
        docker-compose exec postgres psql -U eecs_admin -d eecs_db
        ;;
    redis-shell)
        print_header "Redis CLI"
        docker-compose exec redis redis-cli -a RedisPass123!
        ;;
    clean)
        print_header "Cleaning Up"
        docker-compose down -v
        print_success "All containers and volumes removed"
        ;;
    help)
        echo "EECS Platform - Docker Compose Commands"
        echo ""
        echo "Usage: $0 {command} [options]"
        echo ""
        echo "Commands:"
        echo "  up                Start all services"
        echo "  down              Stop all services"
        echo "  logs [service]    View service logs (default: backend)"
        echo "  ps                List running services"
        echo "  build             Build Docker images"
        echo "  restart [service] Restart services"
        echo "  db-shell          Open PostgreSQL shell"
        echo "  redis-shell       Open Redis CLI"
        echo "  clean             Remove containers and volumes"
        echo "  help              Show this help message"
        ;;
    *)
        print_error "Unknown command: $1"
        echo "Run '$0 help' for usage information"
        exit 1
        ;;
esac
