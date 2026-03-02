#!/bin/bash

# Backup script for the dataset web app deployment
# This script creates backups of data, configurations, and logs

set -e

# Configuration
DEPLOYMENT_DIR="/home/remixonwin/Documents/agentOS/deployment"
BACKUP_DIR="/home/remixonwin/Documents/agentOS/backups"
LOG_FILE="/home/remixonwin/Documents/agentOS/logs/backup.log"
RETENTION_DAYS=30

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

# Create backup directory
create_backup_dir() {
    local backup_name="backup_$(date +%Y%m%d_%H%M%S)"
    local backup_path="$BACKUP_DIR/$backup_name"
    
    mkdir -p "$backup_path"
    echo "$backup_path"
}

# Backup Docker volumes
backup_volumes() {
    local backup_path=$1
    print_status "Backing up Docker volumes..."
    
    # Backup cache volume
    if docker volume ls | grep -q dataset_cache; then
        docker run --rm -v dataset_cache:/data -v "$backup_path":/backup alpine tar czf /backup/cache.tar.gz -C /data .
        print_status "✓ Cache volume backed up"
    fi
    
    # Backup memory volume
    if docker volume ls | grep -q dataset_memory; then
        docker run --rm -v dataset_memory:/data -v "$backup_path":/backup alpine tar czf /backup/memory.tar.gz -C /data .
        print_status "✓ Memory volume backed up"
    fi
    
    # Backup Redis data
    if docker ps --filter "name=dataset_redis_prod" -q | grep -q .; then
        docker exec dataset_redis_prod redis-cli BGSAVE
        sleep 2
        docker cp dataset_redis_prod:/data/dump.rdb "$backup_path/redis.rdb"
        print_status "✓ Redis data backed up"
    fi
}

# Backup configurations
backup_configs() {
    local backup_path=$1
    print_status "Backing up configurations..."
    
    # Copy configuration files
    cp -r "$DEPLOYMENT_DIR/config" "$backup_path/"
    cp -r "$DEPLOYMENT_DIR/docker" "$backup_path/"
    cp -r "$DEPLOYMENT_DIR/nginx" "$backup_path/"
    
    # Copy environment files
    if [[ -f "/home/remixonwin/Documents/agentOS/.env" ]]; then
        cp "/home/remixonwin/Documents/agentOS/.env" "$backup_path/"
    fi
    
    print_status "✓ Configurations backed up"
}

# Backup application code
backup_code() {
    local backup_path=$1
    print_status "Backing up application code..."
    
    # Copy web app
    cp -r "/home/remixonwin/Documents/agentOS/web_app" "$backup_path/"
    
    # Copy tools
    cp -r "/home/remixonwin/Documents/agentOS/tools" "$backup_path/"
    
    # Copy main application files
    cp "/home/remixonwin/Documents/agentOS/main.py" "$backup_path/"
    cp "/home/remixonwin/Documents/agentOS/agent.py" "$backup_path/"
    cp "/home/remixonwin/Documents/agentOS/config.py" "$backup_path/"
    cp "/home/remixonwin/Documents/agentOS/memory.py" "$backup_path/"
    
    print_status "✓ Application code backed up"
}

# Backup logs
backup_logs() {
    local backup_path=$1
    print_status "Backing up logs..."
    
    # Copy logs if they exist
    if [[ -d "/home/remixonwin/Documents/agentOS/logs" ]]; then
        cp -r "/home/remixonwin/Documents/agentOS/logs" "$backup_path/"
        print_status "✓ Logs backed up"
    fi
}

# Create backup manifest
create_manifest() {
    local backup_path=$1
    local manifest_file="$backup_path/manifest.txt"
    
    cat > "$manifest_file" << EOF
Backup Manifest
================
Backup Date: $(date)
Backup Type: Full
Deployment Directory: $DEPLOYMENT_DIR
Application Version: $(cd /home/remixonwin/Documents/agentOS && git rev-parse HEAD 2>/dev/null || echo "unknown")

Contents:
- Docker volumes (cache, memory, redis)
- Configuration files
- Application source code
- Environment files
- Logs

Restore Instructions:
1. Stop all services: cd $DEPLOYMENT_DIR && docker-compose -f docker-compose.prod.yml down
2. Restore volumes: docker run --rm -v dataset_cache:/data -v $backup_path:/backup alpine tar xzf /backup/cache.tar.gz -C /data
3. Restore configs: cp -r $backup_path/config/* $DEPLOYMENT_DIR/config/
4. Start services: cd $DEPLOYMENT_DIR && docker-compose -f docker-compose.prod.yml up -d
EOF
    
    print_status "✓ Backup manifest created"
}

# Clean old backups
cleanup_old_backups() {
    print_status "Cleaning up old backups (older than $RETENTION_DAYS days)..."
    
    find "$BACKUP_DIR" -maxdepth 1 -type d -name "backup_*" -mtime +$RETENTION_DAYS -exec rm -rf {} \;
    
    print_status "✓ Old backups cleaned up"
}

# Verify backup integrity
verify_backup() {
    local backup_path=$1
    print_status "Verifying backup integrity..."
    
    local errors=0
    
    # Check if backup files exist and are not empty
    local required_files=("cache.tar.gz" "memory.tar.gz" "manifest.txt")
    
    for file in "${required_files[@]}"; do
        if [[ -f "$backup_path/$file" && -s "$backup_path/$file" ]]; then
            print_status "✓ $file exists and is not empty"
        else
            print_error "✗ $file is missing or empty"
            ((errors++))
        fi
    done
    
    # Test tar files
    for tar_file in cache.tar.gz memory.tar.gz; do
        if [[ -f "$backup_path/$tar_file" ]]; then
            if tar -tzf "$backup_path/$tar_file" > /dev/null 2>&1; then
                print_status "✓ $tar_file is valid"
            else
                print_error "✗ $tar_file is corrupted"
                ((errors++))
            fi
        fi
    done
    
    if [[ $errors -eq 0 ]]; then
        print_status "✓ Backup verification passed"
        return 0
    else
        print_error "✗ Backup verification failed ($errors errors)"
        return 1
    fi
}

# List available backups
list_backups() {
    print_status "Available backups:"
    
    if [[ ! -d "$BACKUP_DIR" ]]; then
        print_warning "No backup directory found"
        return
    fi
    
    local backup_count=0
    for backup_dir in "$BACKUP_DIR"/backup_*; do
        if [[ -d "$backup_dir" ]]; then
            local backup_name=$(basename "$backup_dir")
            local backup_date=$(echo "$backup_name" | sed 's/backup_//' | sed 's/_/ /')
            local backup_size=$(du -sh "$backup_dir" | cut -f1)
            
            echo "  $backup_name - $backup_date - $backup_size"
            ((backup_count++))
        fi
    done
    
    if [[ $backup_count -eq 0 ]]; then
        print_warning "No backups found"
    else
        echo ""
        echo "Total: $backup_count backups"
    fi
}

# Restore from backup
restore_backup() {
    local backup_name=$1
    
    if [[ -z "$backup_name" ]]; then
        print_error "Please specify backup name"
        list_backups
        return 1
    fi
    
    local backup_path="$BACKUP_DIR/$backup_name"
    
    if [[ ! -d "$backup_path" ]]; then
        print_error "Backup not found: $backup_name"
        list_backups
        return 1
    fi
    
    print_warning "This will restore from backup: $backup_name"
    print_warning "All current data will be overwritten!"
    read -p "Are you sure? (yes/no): " -r
    
    if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
        print_status "Restore cancelled"
        return 0
    fi
    
    print_status "Starting restore from backup: $backup_name"
    
    # Stop services
    cd "$DEPLOYMENT_DIR"
    docker-compose -f docker-compose.prod.yml down
    
    # Restore volumes
    if [[ -f "$backup_path/cache.tar.gz" ]]; then
        docker run --rm -v dataset_cache:/data -v "$backup_path":/backup alpine tar xzf /backup/cache.tar.gz -C /data
        print_status "✓ Cache volume restored"
    fi
    
    if [[ -f "$backup_path/memory.tar.gz" ]]; then
        docker run --rm -v dataset_memory:/data -v "$backup_path":/backup alpine tar xzf /backup/memory.tar.gz -C /data
        print_status "✓ Memory volume restored"
    fi
    
    if [[ -f "$backup_path/redis.rdb" ]]; then
        docker cp "$backup_path/redis.rdb" dataset_redis_prod:/data/dump.rdb
        print_status "✓ Redis data restored"
    fi
    
    # Restore configurations
    if [[ -d "$backup_path/config" ]]; then
        cp -r "$backup_path/config"/* "$DEPLOYMENT_DIR/config/"
        print_status "✓ Configurations restored"
    fi
    
    # Start services
    docker-compose -f docker-compose.prod.yml up -d
    
    print_status "✅ Restore completed"
}

# Main backup function
create_backup() {
    log "Starting backup process"
    
    local backup_path
    backup_path=$(create_backup_dir)
    
    print_status "Creating backup in: $backup_path"
    
    backup_volumes "$backup_path"
    backup_configs "$backup_path"
    backup_code "$backup_path"
    backup_logs "$backup_path"
    create_manifest "$backup_path"
    
    if verify_backup "$backup_path"; then
        print_status "🎉 Backup completed successfully!"
        log "Backup completed successfully: $backup_path"
        
        # Cleanup old backups
        cleanup_old_backups
    else
        print_error "❌ Backup verification failed!"
        log "Backup verification failed: $backup_path"
        return 1
    fi
}

# Show help
show_help() {
    echo "Usage: $0 [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  create          Create a new backup"
    echo "  list            List available backups"
    echo "  restore <name>  Restore from backup"
    echo "  verify <name>  Verify backup integrity"
    echo "  cleanup         Clean old backups"
    echo "  help            Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 create                    # Create new backup"
    echo "  $0 restore backup_20231201_120000  # Restore from specific backup"
    echo "  $0 list                      # List all backups"
}

# Main script logic
case "${1:-create}" in
    create)
        create_backup
        ;;
    list)
        list_backups
        ;;
    restore)
        restore_backup "$2"
        ;;
    verify)
        if [[ -z "$2" ]]; then
            print_error "Please specify backup name to verify"
            list_backups
            exit 1
        fi
        verify_backup "$BACKUP_DIR/$2"
        ;;
    cleanup)
        cleanup_old_backups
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
