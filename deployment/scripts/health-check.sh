#!/bin/bash

# Health check script for the dataset web app deployment
# This script performs comprehensive health checks on all services

set -e

# Configuration
WEB_APP_URL="http://localhost:8000"
NGINX_URL="http://localhost"
LOG_FILE="/home/remixonwin/Documents/agentOS/logs/health-check.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Logging function
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if service is responding
check_service() {
    local url=$1
    local service_name=$2
    local timeout=${3:-10}
    
    if curl -f --max-time "$timeout" "$url" &> /dev/null; then
        print_status "✓ $service_name is responding"
        return 0
    else
        print_error "✗ $service_name is not responding"
        return 1
    fi
}

# Check Docker containers
check_containers() {
    print_status "Checking Docker containers..."
    
    local containers=("dataset_web_app_prod" "dataset_nginx_prod" "dataset_redis_prod")
    local all_healthy=true
    
    for container in "${containers[@]}"; do
        if docker ps --filter "name=$container" --filter "status=running" | grep -q "$container"; then
            local health=$(docker inspect --format='{{.State.Health.Status}}' "$container" 2>/dev/null || echo "none")
            if [[ "$health" == "healthy" || "$health" == "none" ]]; then
                print_status "✓ Container $container is running and healthy"
            else
                print_error "✗ Container $container is unhealthy ($health)"
                all_healthy=false
            fi
        else
            print_error "✗ Container $container is not running"
            all_healthy=false
        fi
    done
    
    return $([[ "$all_healthy" == true ]] && echo 0 || echo 1)
}

# Check web app functionality
check_web_app_functionality() {
    print_status "Checking web app functionality..."
    
    # Check main page
    if curl -f --max-time 10 "$WEB_APP_URL/" &> /dev/null; then
        print_status "✓ Main page loads correctly"
    else
        print_error "✗ Main page failed to load"
        return 1
    fi
    
    # Check static files
    if curl -f --max-time 10 "$WEB_APP_URL/static/css/style.css" &> /dev/null; then
        print_status "✓ Static CSS files are accessible"
    else
        print_error "✗ Static CSS files are not accessible"
        return 1
    fi
    
    # Check JavaScript files
    if curl -f --max-time 10 "$WEB_APP_URL/static/js/app.js" &> /dev/null; then
        print_status "✓ JavaScript files are accessible"
    else
        print_error "✗ JavaScript files are not accessible"
        return 1
    fi
    
    return 0
}

# Check API endpoints
check_api_endpoints() {
    print_status "Checking API endpoints..."
    
    local endpoints=(
        "/health"
        "/api/trending"
        "/api/search?q=test"
    )
    
    local all_working=true
    
    for endpoint in "${endpoints[@]}"; do
        if curl -f --max-time 15 "$WEB_APP_URL$endpoint" &> /dev/null; then
            print_status "✓ API endpoint $endpoint is working"
        else
            print_error "✗ API endpoint $endpoint failed"
            all_working=false
        fi
    done
    
    return $([[ "$all_working" == true ]] && echo 0 || echo 1)
}

# Check database connectivity
check_database() {
    print_status "Checking database connectivity..."
    
    # Check Redis
    if docker exec dataset_redis_prod redis-cli ping &> /dev/null; then
        print_status "✓ Redis is responding"
    else
        print_error "✗ Redis is not responding"
        return 1
    fi
    
    return 0
}

# Check SSL certificates
check_ssl() {
    print_status "Checking SSL certificates..."
    
    if [[ -f "/home/remixonwin/Documents/agentOS/deployment/nginx/ssl/cert.pem" ]]; then
        local cert_file="/home/remixonwin/Documents/agentOS/deployment/nginx/ssl/cert.pem"
        local expiry_date=$(openssl x509 -in "$cert_file" -noout -enddate | cut -d= -f2)
        local expiry_timestamp=$(date -d "$expiry_date" +%s)
        local current_timestamp=$(date +%s)
        local days_until_expiry=$(( (expiry_timestamp - current_timestamp) / 86400 ))
        
        if [[ $days_until_expiry -gt 30 ]]; then
            print_status "✓ SSL certificate is valid ($days_until_expiry days remaining)"
        elif [[ $days_until_expiry -gt 7 ]]; then
            print_warning "⚠ SSL certificate expires in $days_until_expiry days"
        else
            print_error "✗ SSL certificate expires soon ($days_until_expiry days)"
            return 1
        fi
    else
        print_warning "⚠ SSL certificate not found (HTTP only mode)"
    fi
    
    return 0
}

# Check system resources
check_system_resources() {
    print_status "Checking system resources..."
    
    # Check disk space
    local disk_usage=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
    if [[ $disk_usage -lt 80 ]]; then
        print_status "✓ Disk usage is acceptable ($disk_usage%)"
    elif [[ $disk_usage -lt 90 ]]; then
        print_warning "⚠ Disk usage is high ($disk_usage%)"
    else
        print_error "✗ Disk usage is critical ($disk_usage%)"
        return 1
    fi
    
    # Check memory usage
    local memory_usage=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
    if [[ $memory_usage -lt 80 ]]; then
        print_status "✓ Memory usage is acceptable ($memory_usage%)"
    elif [[ $memory_usage -lt 90 ]]; then
        print_warning "⚠ Memory usage is high ($memory_usage%)"
    else
        print_error "✗ Memory usage is critical ($memory_usage%)"
        return 1
    fi
    
    return 0
}

# Check performance
check_performance() {
    print_status "Checking performance..."
    
    # Test response time
    local response_time=$(curl -o /dev/null -s -w '%{time_total}' --max-time 10 "$WEB_APP_URL/health")
    local response_time_ms=$(echo "$response_time * 1000" | bc)
    
    if (( $(echo "$response_time < 1.0" | bc -l) )); then
        print_status "✓ Response time is good (${response_time_ms}ms)"
    elif (( $(echo "$response_time < 3.0" | bc -l) )); then
        print_warning "⚠ Response time is acceptable (${response_time_ms}ms)"
    else
        print_error "✗ Response time is poor (${response_time_ms}ms)"
        return 1
    fi
    
    return 0
}

# Generate health report
generate_report() {
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    local report_file="/home/remixonwin/Documents/agentOS/logs/health-report-$(date +%Y%m%d).txt"
    
    {
        echo "Health Check Report - $timestamp"
        echo "=================================="
        echo ""
        
        echo "Docker Containers:"
        docker ps --filter "name=dataset_" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
        echo ""
        
        echo "System Resources:"
        echo "Disk Usage: $(df -h / | awk 'NR==2 {print $5}')"
        echo "Memory Usage: $(free -h | awk 'NR==2{printf "%s/%s", $3, $2}')"
        echo "CPU Load: $(uptime | awk -F'load average:' '{print $2}')"
        echo ""
        
        echo "Service URLs:"
        echo "Web App: $WEB_APP_URL"
        echo "Nginx: $NGINX_URL"
        echo ""
        
        echo "Recent Logs (last 10 lines):"
        tail -10 "$LOG_FILE" 2>/dev/null || echo "No logs available"
        
    } > "$report_file"
    
    print_status "Health report generated: $report_file"
}

# Main health check function
main_health_check() {
    log "Starting comprehensive health check"
    
    local exit_code=0
    
    # Run all checks
    check_containers || exit_code=1
    check_service "$WEB_APP_URL/health" "Web App" || exit_code=1
    check_service "$NGINX_URL/health" "Nginx" || exit_code=1
    check_web_app_functionality || exit_code=1
    check_api_endpoints || exit_code=1
    check_database || exit_code=1
    check_ssl || exit_code=1
    check_system_resources || exit_code=1
    check_performance || exit_code=1
    
    # Generate report
    generate_report
    
    if [[ $exit_code -eq 0 ]]; then
        print_status "🎉 All health checks passed!"
        log "Health check completed successfully"
    else
        print_error "❌ Some health checks failed!"
        log "Health check completed with errors"
    fi
    
    return $exit_code
}

# Quick health check
quick_check() {
    print_status "Running quick health check..."
    
    if check_service "$WEB_APP_URL/health" "Web App" && \
       check_service "$NGINX_URL/health" "Nginx"; then
        print_status "🎉 Quick health check passed!"
        return 0
    else
        print_error "❌ Quick health check failed!"
        return 1
    fi
}

# Show help
show_help() {
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  full      Run comprehensive health check"
    echo "  quick     Run quick health check"
    echo "  containers Check Docker containers only"
    echo "  api       Check API endpoints only"
    echo "  resources Check system resources only"
    echo "  report    Generate health report"
    echo "  help      Show this help message"
}

# Main script logic
case "${1:-full}" in
    full)
        main_health_check
        ;;
    quick)
        quick_check
        ;;
    containers)
        check_containers
        ;;
    api)
        check_api_endpoints
        ;;
    resources)
        check_system_resources
        ;;
    report)
        generate_report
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
