#!/bin/bash

# EECS Platform - Quick Start & Deployment Guide
# This script automates the initial setup and deployment

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
PROJECT_DIR="/root/go/eecs-platform"
NGINX_CONFIG="/etc/nginx/sites-enabled/go.mapcure.com"
DOCKER_HOST="unix:///var/run/docker.sock"

# Functions
print_header() {
    echo -e "\n${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║${NC} $1"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

check_prerequisites() {
    print_header "Checking Prerequisites"
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed"
        exit 1
    fi
    print_success "Docker is installed"
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed"
        exit 1
    fi
    print_success "Docker Compose is installed"
    
    # Check nginx
    if ! command -v nginx &> /dev/null; then
        print_error "Nginx is not installed"
        exit 1
    fi
    print_success "Nginx is installed"
}

setup_project() {
    print_header "Setting Up Project"
    
    # Create .env file if it doesn't exist
    if [ ! -f "$PROJECT_DIR/.env" ]; then
        print_info "Creating .env file..."
        cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
        # Generate a new secret key
        SECRET=$(openssl rand -hex 32)
        sed -i "s/your-super-secret-key-change-in-production-.*/your-super-secret-key-$SECRET/" "$PROJECT_DIR/.env"
        print_success ".env file created"
    else
        print_info ".env file already exists"
    fi
    
    # Create directories if needed
    mkdir -p "$PROJECT_DIR/logs"
    print_success "Directories created"
}

build_docker_images() {
    print_header "Building Docker Images"
    
    cd "$PROJECT_DIR"
    docker-compose build --no-cache
    print_success "Docker images built successfully"
}

start_services() {
    print_header "Starting Services"
    
    cd "$PROJECT_DIR"
    docker-compose up -d
    
    # Wait for services to be ready
    print_info "Waiting for services to start..."
    sleep 10
    
    # Check service health
    if docker-compose ps | grep -q "healthy"; then
        print_success "Services started successfully"
    else
        print_info "Services starting (may take a moment)..."
    fi
}

setup_nginx() {
    print_header "Configuring Nginx"
    
    # Test nginx configuration
    if ! sudo nginx -t 2>/dev/null; then
        print_error "Nginx configuration test failed"
        return 1
    fi
    print_success "Nginx configuration is valid"
    
    # Reload nginx
    sudo systemctl reload nginx
    print_success "Nginx reloaded"
}

display_service_info() {
    print_header "Service Information"
    
    echo "EECS Platform is now running on the following ports:"
    echo ""
    echo -e "${BLUE}Database & Cache:${NC}"
    echo "  • PostgreSQL: localhost:3411"
    echo "    User: eecs_admin | Password: SecurePass123!"
    echo "  • Redis: localhost:3412"
    echo "    Password: RedisPass123!"
    echo ""
    echo -e "${BLUE}Application Services:${NC}"
    echo "  • Frontend: http://localhost:3414"
    echo "  • Backend API: http://localhost:3413"
    echo "  • API Docs: http://localhost:3413/docs"
    echo ""
    echo -e "${BLUE}Management Tools:${NC}"
    echo "  • Adminer (DB UI): http://localhost:3417"
    echo "  • Redis Commander: http://localhost:3418"
    echo "  • Prometheus (Metrics): http://localhost:3419"
    echo "  • Grafana (Dashboards): http://localhost:3420"
    echo "    User: admin | Password: admin"
    echo ""
    echo -e "${BLUE}Via Domain (go.mapcure.com):${NC}"
    echo "  • Frontend: http://go.mapcure.com"
    echo "  • API: http://go.mapcure.com/api/v1/..."
    echo ""
}

display_usage() {
    print_header "Available Commands"
    
    echo "View logs:"
    echo "  docker-compose -f $PROJECT_DIR/docker-compose.yml logs -f backend"
    echo ""
    echo "Stop services:"
    echo "  docker-compose -f $PROJECT_DIR/docker-compose.yml down"
    echo ""
    echo "Access database:"
    echo "  docker-compose -f $PROJECT_DIR/docker-compose.yml exec postgres psql -U eecs_admin -d eecs_db"
    echo ""
    echo "Access Redis:"
    echo "  docker-compose -f $PROJECT_DIR/docker-compose.yml exec redis redis-cli -a RedisPass123!"
    echo ""
}

main() {
    echo -e "${BLUE}"
    cat << "EOF"
╔═══════════════════════════════════════════════════════════════╗
║     EECS Certificate Platform - Setup & Deployment          ║
║     European Energy Certificate System                        ║
╚═══════════════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
    
    # Run setup steps
    check_prerequisites
    setup_project
    build_docker_images
    start_services
    setup_nginx
    display_service_info
    display_usage
    
    print_header "Setup Complete! 🎉"
    print_success "EECS Platform is ready for use"
    print_info "Next: Visit http://go.mapcure.com or http://localhost:3414"
}

# Run main function
main
