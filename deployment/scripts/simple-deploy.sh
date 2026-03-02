#!/bin/bash

# Simple deployment script for dataset web app
# Compatible with current Docker Compose version

set -e

# Configuration
DEPLOYMENT_DIR="/home/remixonwin/Documents/agentOS/deployment"
WEB_APP_DIR="/home/remixonwin/Documents/agentOS"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p "$WEB_APP_DIR/cache"
    mkdir -p "$WEB_APP_DIR/logs"
    mkdir -p "$WEB_APP_DIR/memory_storage"
    
    print_status "Directories created"
}

# Stop existing containers
stop_containers() {
    print_status "Stopping existing containers..."
    
    # Stop and remove existing containers
    docker stop dataset_web_app dataset_nginx dataset_redis 2>/dev/null || true
    docker rm dataset_web_app dataset_nginx dataset_redis 2>/dev/null || true
    
    print_status "Containers stopped"
}

# Build and start web app directly
start_web_app() {
    print_status "Starting web app..."
    
    # Build and run web app container
    cd "$WEB_APP_DIR"
    
    # Build image
    docker build -t dataset-web-app -f deployment/docker/Dockerfile .
    
    # Run web app container
    docker run -d \
        --name dataset_web_app \
        -p 8000:8000 \
        -v "$WEB_APP_DIR/cache:/app/cache" \
        -v "$WEB_APP_DIR/logs:/app/logs" \
        -e PYTHONPATH=/app \
        -e WEB_APP_HOST=0.0.0.0 \
        -e WEB_APP_PORT=8000 \
        dataset-web-app
    
    print_status "Web app started on port 8000"
}

# Start nginx reverse proxy
start_nginx() {
    print_status "Starting nginx reverse proxy..."
    
    # Run nginx container
    docker run -d \
        --name dataset_nginx \
        -p 80:80 \
        -p 443:443 \
        -v "$DEPLOYMENT_DIR/nginx/nginx.conf:/etc/nginx/nginx.conf" \
        -v "$DEPLOYMENT_DIR/nginx/ssl:/etc/nginx/ssl" \
        -v "$WEB_APP_DIR/web_app/static:/var/www/static" \
        --link dataset_web_app:web_app \
        nginx:alpine
    
    print_status "Nginx started on ports 80/443"
}

# Wait for services to be ready
wait_for_services() {
    print_status "Waiting for services to be ready..."
    
    # Wait for web app
    for i in {1..30}; do
        if curl -f http://localhost:8000/health &> /dev/null; then
            print_status "✓ Web app is healthy"
            break
        fi
        
        if [[ $i -eq 30 ]]; then
            print_error "✗ Web app failed to become healthy"
            return 1
        fi
        
        sleep 2
    done
    
    # Wait for nginx
    for i in {1..15}; do
        if curl -f http://localhost/health &> /dev/null; then
            print_status "✓ Nginx is healthy"
            break
        fi
        
        if [[ $i -eq 15 ]]; then
            print_error "✗ Nginx failed to become healthy"
            return 1
        fi
        
        sleep 2
    done
}

# Run health checks
run_health_checks() {
    print_status "Running health checks..."
    
    # Check web app
    if curl -f http://localhost:8000/health &> /dev/null; then
        print_status "✓ Web app health check passed"
    else
        print_error "✗ Web app health check failed"
        return 1
    fi
    
    # Check nginx
    if curl -f http://localhost/health &> /dev/null; then
        print_status "✓ Nginx health check passed"
    else
        print_error "✗ Nginx health check failed"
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
    
    echo "Running containers:"
    docker ps --filter "name=dataset_" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    
    echo ""
    print_status "Service URLs:"
    echo "  Web App: http://localhost:8000"
    echo "  Main Site: http://localhost"
    echo "  Health: http://localhost/health"
    echo "  API: http://localhost/api/"
}

# Main deployment function
deploy() {
    print_status "Starting simple deployment..."
    
    create_directories
    stop_containers
    start_web_app
    start_nginx
    wait_for_services
    run_health_checks
    show_status
    
    print_status "🎉 Deployment completed successfully!"
}

# Stop services
stop() {
    print_status "Stopping all services..."
    docker stop dataset_web_app dataset_nginx 2>/dev/null || true
    docker rm dataset_web_app dataset_nginx 2>/dev/null || true
    print_status "Services stopped"
}

# Show logs
show_logs() {
    print_status "Showing logs..."
    docker logs -f dataset_web_app 2>/dev/null || echo "Web app container not running"
}

# Show help
show_help() {
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  deploy    Deploy web application"
    echo "  stop      Stop all services"
    echo "  status    Show deployment status"
    echo "  logs      Show service logs"
    echo "  health    Run health checks"
    echo "  help      Show this help message"
}

# Main script logic
case "${1:-deploy}" in
    deploy)
        deploy
        ;;
    stop)
        stop
        ;;
    status)
        show_status
        ;;
    health)
        run_health_checks
        ;;
    logs)
        show_logs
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
