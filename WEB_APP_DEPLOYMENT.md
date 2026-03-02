# Web App Deployment Guide

This guide provides step-by-step instructions for deploying the Telegram mini-app web interface for the Hugging Face dataset integration system.

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.9+
- Domain name (for SSL)
- SSL certificate (Let's Encrypt recommended)

### One-Click Deployment

```bash
# Clone and navigate to deployment directory
cd /home/remixonwin/Documents/agentOS/deployment

# Run deployment script
./scripts/deploy.sh deploy
```

## 📋 Detailed Deployment Steps

### Step 1: Environment Setup

1. **Install Docker and Docker Compose**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install docker.io docker-compose
sudo usermod -aG docker $USER

# Start Docker service
sudo systemctl start docker
sudo systemctl enable docker
```

2. **Create SSL Certificate**
```bash
# Create SSL directory
mkdir -p deployment/nginx/ssl

# Generate self-signed certificate (for testing)
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout deployment/nginx/ssl/key.pem \
    -out deployment/nginx/ssl/cert.pem \
    -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"

# For production, use Let's Encrypt:
# sudo apt install certbot
# sudo certbot certonly --standalone -d yourdomain.com
# sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem deployment/nginx/ssl/cert.pem
# sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem deployment/nginx/ssl/key.pem
```

3. **Configure Environment Variables**
```bash
# Copy and edit production environment file
cp deployment/config/.env.prod deployment/.env

# Edit with your actual values
nano deployment/.env
```

### Step 2: Deploy the Application

1. **Run the Deployment Script**
```bash
cd deployment
./scripts/deploy.sh deploy
```

2. **Verify Deployment**
```bash
# Run health check
./scripts/health-check.sh quick

# Check service status
./scripts/deploy.sh status
```

### Step 3: Configure Telegram Integration

1. **Update Bot Commands**
```python
# In main.py, add WebApp launch buttons
# The deployment script will handle this automatically
```

2. **Test WebApp Integration**
```bash
# Test the web app
curl http://localhost/health

# Test API endpoints
curl http://localhost/api/trending
```

## 🛠️ Management Commands

### Deployment Management

```bash
# Deploy new version
./scripts/deploy.sh deploy

# Rollback to previous version
./scripts/deploy.sh rollback

# Check deployment status
./scripts/deploy.sh status

# Restart services
./scripts/deploy.sh restart

# Stop services
./scripts/deploy.sh stop

# View logs
./scripts/deploy.sh logs
```

### Health Monitoring

```bash
# Full health check
./scripts/health-check.sh full

# Quick health check
./scripts/health-check.sh quick

# Check specific components
./scripts/health-check.sh containers
./scripts/health-check.sh api
./scripts/health-check.sh resources

# Generate health report
./scripts/health-check.sh report
```

### Backup Management

```bash
# Create backup
./scripts/backup.sh create

# List available backups
./scripts/backup.sh list

# Restore from backup
./scripts/backup.sh restore backup_20231201_120000

# Verify backup integrity
./scripts/backup.sh verify backup_20231201_120000

# Clean old backups
./scripts/backup.sh cleanup
```

## 🔧 Configuration

### Environment Variables

Key environment variables in `deployment/.env`:

```env
# Web App Configuration
WEB_APP_HOST=0.0.0.0
WEB_APP_PORT=8000
WEB_APP_WORKERS=4

# Hugging Face Configuration
HF_TOKEN=your_hf_token_here
DATASET_CACHE_DIR=/app/cache/datasets
ENABLE_DATASET_CACHE=true

# Security Configuration
SECRET_KEY=your_secret_key_here
CORS_ORIGINS=https://t.me,https://web.telegram.org

# Performance Configuration
MAX_CONNECTIONS=100
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_WINDOW=1
```

### Nginx Configuration

The Nginx configuration (`deployment/nginx/nginx.conf`) includes:

- SSL termination
- Rate limiting
- Static file serving
- API proxying
- Security headers
- Gzip compression

### Docker Configuration

The Docker setup includes:

- **Web App Container**: FastAPI application with Gunicorn
- **Nginx Container**: Reverse proxy with SSL
- **Redis Container**: Caching and session storage

## 🔒 Security Considerations

### SSL/TLS

- HTTPS enforced by default
- Modern SSL configuration (TLS 1.2+)
- HSTS header for additional security

### Rate Limiting

- API endpoints: 10 requests/second
- Search endpoint: 5 requests/second
- Per-IP rate limiting

### Access Control

- No public admin endpoints
- Sensitive files blocked
- CORS restricted to Telegram domains

### Data Protection

- User data isolation
- Cache file permissions
- No sensitive data in logs

## 📊 Monitoring

### Health Checks

The application provides comprehensive health checks:

```json
{
  "status": "healthy",
  "timestamp": 1703123456.789,
  "version": "1.0.0",
  "services": {
    "web_app": "healthy",
    "huggingface_tools": "available",
    "cache": "accessible"
  },
  "metrics": {
    "memory_usage_mb": 45.67,
    "cpu_percent": 12.3,
    "uptime_seconds": 1703123456
  }
}
```

### Logging

- Structured JSON logging
- Log rotation configured
- Error tracking integration ready

### Metrics

- Memory usage monitoring
- CPU usage tracking
- Response time measurement
- Request counting

## 🔄 CI/CD Integration

### GitHub Actions Example

```yaml
name: Deploy Web App
on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to production
        run: |
          cd deployment
          ./scripts/deploy.sh deploy
      - name: Run health check
        run: |
          cd deployment
          ./scripts/health-check.sh quick
```

## 🚨 Troubleshooting

### Common Issues

1. **Port Already in Use**
```bash
# Check what's using port 8000
sudo netstat -tulpn | grep :8000

# Kill the process
sudo kill -9 <PID>
```

2. **SSL Certificate Issues**
```bash
# Check certificate validity
openssl x509 -in deployment/nginx/ssl/cert.pem -text -noout

# Regenerate certificate
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout deployment/nginx/ssl/key.pem \
    -out deployment/nginx/ssl/cert.pem
```

3. **Docker Container Issues**
```bash
# Check container logs
docker-compose -f deployment/docker-compose.prod.yml logs web-app

# Restart specific service
docker-compose -f deployment/docker-compose.prod.yml restart web-app

# Rebuild container
docker-compose -f deployment/docker-compose.prod.yml up --build -d web-app
```

4. **Performance Issues**
```bash
# Check system resources
df -h
free -h
docker stats

# Check application logs for errors
./scripts/deploy.sh logs | grep ERROR
```

### Debug Mode

For debugging, you can run the application directly:

```bash
# Run web app directly
cd web_app
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Run with debug logging
LOG_LEVEL=DEBUG uvicorn main:app --host 0.0.0.0 --port 8000
```

## 📈 Performance Optimization

### Production Tuning

1. **Worker Configuration**
```python
# In gunicorn.conf.py
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn.workers.UvicornWorker"
max_requests = 1000
```

2. **Nginx Optimization**
```nginx
# Enable HTTP/2
listen 443 ssl http2;

# Optimize keepalive
keepalive_timeout 65;
keepalive_requests 100;

# Enable caching
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

3. **Database Optimization**
```bash
# Redis configuration
maxmemory 256mb
maxmemory-policy allkeys-lru
```

## 🌐 Domain Setup

### Domain Configuration

1. **DNS Setup**
   - Point your domain to the server IP
   - Create A record for `@` and `www`

2. **SSL Certificate**
   ```bash
   # Let's Encrypt
   sudo certbot certonly --standalone -d yourdomain.com
   ```

3. **Nginx Update**
   ```nginx
   server_name yourdomain.com www.yourdomain.com;
   ```

### Telegram WebApp Integration

1. **Update Bot Commands**
   - Add WebApp launch buttons to bot
   - Configure WebApp initialization parameters

2. **Test Integration**
   - Test WebApp launch from Telegram
   - Verify data passing between bot and web app

## 📞 Support

### Getting Help

1. **Check Logs**
   ```bash
   ./scripts/deploy.sh logs
   ./scripts/health-check.sh report
   ```

2. **Review Documentation**
   - This deployment guide
   - API documentation
   - Troubleshooting section

3. **Community Support**
   - GitHub Issues
   - Documentation updates

### Maintenance Schedule

- **Daily**: Health checks and log monitoring
- **Weekly**: Backup verification and cleanup
- **Monthly**: Security updates and performance review
- **Quarterly**: SSL certificate renewal and system updates

---

## 🎉 Success Criteria

Your deployment is successful when:

- ✅ Web app loads at `https://yourdomain.com`
- ✅ Health check returns healthy status
- ✅ API endpoints respond correctly
- ✅ SSL certificate is valid
- ✅ Telegram WebApp integration works
- ✅ Performance meets requirements (<3s load time)
- ✅ Monitoring and logging are functional

The web app is now ready for production use with comprehensive monitoring, backup, and maintenance procedures in place!
