#!/bin/bash

# Deployment script for the dataset web app
# This script handles the complete deployment process

set -e  # Exit on any error

# Configuration
DEPLOYMENT_DIR="/home/remixonwin/Documents/agentOS/deployment"
BACKUP_DIR="/home/remixonwin/Documents/agentOS/backups"
LOG_FILE="/home/remixonwin/Documents/agentOS/logs/deploy.log"
COMPOSE_FILE="docker/docker-compose.yml"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

# Print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
check_root() {
    if [[ $EUID -eq 0 ]]; then
        print_error "This script should not be run as root"
        exit 1
    fi
}

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed"
        exit 1
    fi
    
    # Check if Docker Compose is installed
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed"
        exit 1
    fi
    
    # Check if directories exist
    if [[ ! -d "$DEPLOYMENT_DIR" ]]; then
        print_error "Deployment directory not found: $DEPLOYMENT_DIR"
        exit 1
    fi
    
    print_status "Prerequisites check passed"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p "$BACKUP_DIR"
    mkdir -p "/home/remixonwin/Documents/agentOS/logs"
    mkdir -p "/home/remixonwin/Documents/agentOS/cache"
    mkdir -p "/home/remixonwin/Documents/agentOS/memory_storage"
    
    print_status "Directories created"
}

# Backup current deployment
backup_current() {
    print_status "Backing up current deployment..."
    
    if docker-compose -f "$DEPLOYMENT_DIR/$COMPOSE_FILE" ps -q | grep -q .; then
        BACKUP_NAME="backup_$(date +%Y%m%d_%H%M%S)"
        mkdir -p "$BACKUP_DIR/$BACKUP_NAME"
        
        # Backup volumes
        docker run --rm -v dataset_cache:/data -v "$BACKUP_DIR/$BACKUP_NAME":/backup alpine tar czf /backup/cache.tar.gz -C /data .
        docker run --rm -v dataset_memory:/data -v "$BACKUP_DIR/$BACKUP_NAME":/backup alpine tar czf /backup/memory.tar.gz -C /data .
        
        print_status "Backup created: $BACKUP_NAME"
    else
        print_warning "No running containers to backup"
    fi
}

# Stop current services
stop_services() {
    print_status "Stopping current services..."
    
    cd "$DEPLOYMENT_DIR"
    docker-compose -f "$COMPOSE_FILE" down || true
    
    print_status "Services stopped"
}

# Pull latest images
pull_images() {
    print_status "Pulling latest images..."
    
    cd "$DEPLOYMENT_DIR"
    docker-compose -f "$COMPOSE_FILE" pull
    
    print_status "Images pulled"
}

# Build and start services
start_services() {
    print_status "Building and starting services..."
    
    cd "$DEPLOYMENT_DIR"
    
    # Build images
    docker-compose -f "$COMPOSE_FILE" build
    
    # Start services
    docker-compose -f "$COMPOSE_FILE" up -d
    
    print_status "Services started"
}

# Wait for services to be healthy
wait_for_health() {
    print_status "Waiting for services to be healthy..."
    
    # Wait for web app to be healthy
    for i in {1..30}; do
        if curl -f http://localhost:8000/health &> /dev/null; then
            print_status "Web app is healthy"
            break
        fi
        
        if [[ $i -eq 30 ]]; then
            print_error "Web app failed to become healthy"
            exit 1
        fi
        
        sleep 2
    done
    
    # Wait for nginx to be healthy
    for i in {1..15}; do
        if curl -f http://localhost/health &> /dev/null; then
            print_status "Nginx is healthy"
            break
        fi
        
        if [[ $i -eq 15 ]]; then
            print_error "Nginx failed to become healthy"
            exit 1
        fi
        
        sleep 2
    done
}

# Run health checks
run_health_checks() {
    print_status "Running comprehensive health checks..."
    
    # Check web app
    if curl -f http://localhost:8000/health &> /dev/null; then
        print_status "✓ Web app health check passed"
    else
        print_error "✗ Web app health check failed"
        return 1
    fi
    
    # Check main page
    if curl -f http://localhost/ &> /dev/null; then
        print_status "✓ Main page health check passed"
    else
        print_error "✗ Main page health check failed"
        return 1
    fi
    
    # Check API endpoints
    if curl -f "http://localhost/api/trending" &> /dev/null; then
        print_status "✓ API health check passed"
    else
        print_error "✗ API health check failed"
        return 1
    fi
    
    print_status "All health checks passed"
}

# Show deployment status
show_status() {
    print_status "Deployment status:"
    
    cd "$DEPLOYMENT_DIR"
    docker-compose -f "$COMPOSE_FILE" ps
    
    echo ""
    print_status "Service URLs:"
    echo "  Web App: https://localhost"
    echo "  Health: https://localhost/health"
    echo "  API: https://localhost/api/"
}

# Cleanup old images
cleanup() {
    print_status "Cleaning up old Docker images..."
    
    docker image prune -f
    docker volume prune -f
    
    print_status "Cleanup completed"
}

# Main deployment function
deploy() {
    log "Starting deployment process"
    
    check_root
    check_prerequisites
    
    stop_services
    
    pull_images
    
    start_services
    
    wait_for_health
    
    run_health_checks
    
    show_status
    
    cleanup
    
    log "Deployment completed successfully"
    print_status "🎉 Deployment completed successfully!"
}

# Rollback function
rollback() {
    print_warning "Rolling back to previous deployment..."
    
    # Find latest backup
    LATEST_BACKUP=$(ls -t "$BACKUP_DIR" | head -n 1)
    
    if [[ -z "$LATEST_BACKUP" ]]; then
        print_error "No backup found for rollback"
        exit 1
    fi
    
    print_status "Rolling back to: $LATEST_BACKUP"
    
    # Stop current services
    stop_services
    
    # Restore volumes
    docker run --rm -v dataset_cache:/data -v "$BACKUP_DIR/$LATEST_BACKUP":/backup alpine tar xzf /backup/cache.tar.gz -C /data
    docker run --rm -v dataset_memory:/data -v "$BACKUP_DIR/$LATEST_BACKUP":/backup alpine tar xzf /backup/memory.tar.gz -C /data
    
    # Restart services
    start_services
    wait_for_health
    show_status
    
    print_status "Rollback completed"
}

# Show help
show_help() {
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  deploy    Deploy the web application"
    echo "  rollback  Rollback to previous deployment"
    echo "  status    Show current deployment status"
    echo "  health    Run health checks"
    echo "  stop      Stop all services"
    echo "  restart   Restart all services"
    echo "  logs      Show service logs"
    echo "  help      Show this help message"
}

# Main script logic
case "${1:-deploy}" in
    deploy)
        deploy
        ;;
    rollback)
        rollback
        ;;
    status)
        cd "$DEPLOYMENT_DIR"
        docker-compose -f "$COMPOSE_FILE" ps
        ;;
    health)
        run_health_checks
        ;;
    stop)
        cd "$DEPLOYMENT_DIR"
        docker-compose -f "$COMPOSE_FILE" down
        print_status "Services stopped"
        ;;
    restart)
        cd "$DEPLOYMENT_DIR"
        docker-compose -f "$COMPOSE_FILE" restart
        wait_for_health
        print_status "Services restarted"
        ;;
    logs)
        cd "$DEPLOYMENT_DIR"
        docker-compose -f "$COMPOSE_FILE" logs -f
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        show_help
        exit 1
        ;;
esac
