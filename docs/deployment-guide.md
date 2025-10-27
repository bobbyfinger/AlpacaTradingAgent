# Production Deployment Guide

**Chutes.ai LLM Provider Integration**
**Version:** 1.0.0  
**Last Updated:** 2025-10-26

---

## Overview

This guide provides comprehensive instructions for deploying the Chutes.ai LLM Provider Integration system to production environments. The deployment includes monitoring, alerting, and health checking capabilities to ensure reliable operation.

## Prerequisites

### System Requirements

- **Operating System:** Linux (Ubuntu 20.04+ recommended) or macOS 10.15+
- **Python:** 3.9 or higher
- **Memory:** Minimum 4GB RAM, 8GB+ recommended
- **Storage:** Minimum 10GB free space
- **Network:** Stable internet connection for API access

### Required Services

- **Redis:** For caching and session management (optional but recommended)
- **PostgreSQL/MySQL:** For persistent storage (optional)
- **Docker:** For containerized deployment (recommended)
- **Nginx:** For reverse proxy (production)

### API Keys and Configuration

- **OpenAI API Key:** Required for OpenAI provider
- **Chutes.ai API Key:** Required for Chutes.ai provider
- **Monitoring Configuration:** Email/webhook settings for alerts

---

## Deployment Architecture

### Component Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web UI       │    │      CLI        │    │  Monitoring     │
│   (Dash)       │    │   Interface     │    │   Dashboard     │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          └──────────────────────┼──────────────────────┘
                                 │
                    ┌─────────────┴─────────────┐
                    │   Provider Registry        │
                    │   (OpenAI + Chutes.ai)   │
                    └─────────────┬─────────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │   BaseAgent Layer         │
                    │   (Trading Analysis)      │
                    └─────────────┬─────────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │   Data Sources            │
                    │   (Market, News, etc.)   │
                    └───────────────────────────┘
```

### Monitoring Stack

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Metrics       │    │   Health        │    │   Alerts        │
│   Collection    │    │   Checking     │    │   Management    │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          └──────────────────────┼──────────────────────┘
                                 │
                    ┌─────────────┴─────────────┐
                    │   Monitoring Dashboard     │
                    │   (Web Interface)        │
                    └───────────────────────────┘
```

---

## Installation Methods

### Method 1: Docker Deployment (Recommended)

#### 1.1 Build Docker Image

```bash
# Clone the repository
git clone <repository-url>
cd bot_H/feature/add-chute-provider

# Build Docker image
docker build -t trading-agents:latest .

# Or use docker-compose for full stack
docker-compose build
```

#### 1.2 Environment Configuration

Create `.env` file:

```bash
# API Keys
OPENAI_API_KEY=your_openai_api_key_here
CHUTES_API_KEY=your_chutes_api_key_here

# Database Configuration (optional)
DATABASE_URL=postgresql://user:password@localhost:5432/trading_agents
REDIS_URL=redis://localhost:6379/0

# Monitoring Configuration
MONITORING_ENABLED=true
ALERT_EMAIL_SMTP_HOST=smtp.gmail.com
ALERT_EMAIL_SMTP_PORT=587
ALERT_EMAIL_USERNAME=your_email@gmail.com
ALERT_EMAIL_PASSWORD=your_app_password
ALERT_EMAIL_TO=admin@yourcompany.com

# Web UI Configuration
WEB_UI_HOST=0.0.0.0
WEB_UI_PORT=8050
WEB_UI_DEBUG=false

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/trading-agents/app.log
```

#### 1.3 Deploy with Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  trading-agents:
    build: .
    ports:
      - "8050:8050"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - CHUTES_API_KEY=${CHUTES_API_KEY}
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - MONITORING_ENABLED=true
    volumes:
      - ./logs:/var/log/trading-agents
      - ./data:/app/data
    restart: unless-stopped
    depends_on:
      - redis
      - postgres

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=trading_agents
      - POSTGRES_USER=trading_user
      - POSTGRES_PASSWORD=secure_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - trading-agents
    restart: unless-stopped

volumes:
  redis_data:
  postgres_data:
```

#### 1.4 Start Services

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f trading-agents
```

### Method 2: Manual Installation

#### 2.1 System Dependencies

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y python3.9 python3.9-venv python3.9-dev
sudo apt install -y postgresql postgresql-contrib redis-server
sudo apt install -y nginx

# CentOS/RHEL
sudo yum update
sudo yum install -y python39 python39-devel
sudo yum install -y postgresql-server redis nginx
```

#### 2.2 Python Environment

```bash
# Create virtual environment
python3.9 -m venv trading-agents-env
source trading-agents-env/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

#### 2.3 Application Setup

```bash
# Create application directory
sudo mkdir -p /opt/trading-agents
sudo chown $USER:$USER /opt/trading-agents
cd /opt/trading-agents

# Copy application files
cp -r /path/to/bot_H/feature/add-chute-provider/* .

# Create necessary directories
mkdir -p logs data config
```

#### 2.4 System Service

Create systemd service file:

```ini
# /etc/systemd/system/trading-agents.service
[Unit]
Description=Trading Agents with Chutes.ai Integration
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=trading-agents
Group=trading-agents
WorkingDirectory=/opt/trading-agents
Environment=PATH=/opt/trading-agents/venv/bin
ExecStart=/opt/trading-agents/venv/bin/python run_webui_dash.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable trading-agents
sudo systemctl start trading-agents
sudo systemctl status trading-agents
```

---

## Configuration

### Environment Variables

#### Core Configuration

| Variable | Required | Default | Description |
|----------|-----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | - | OpenAI API key |
| `CHUTES_API_KEY` | Yes | - | Chutes.ai API key |
| `DEFAULT_PROVIDER` | No | `openai` | Default LLM provider |
| `LOG_LEVEL` | No | `INFO` | Logging level |

#### Monitoring Configuration

| Variable | Required | Default | Description |
|----------|-----------|----------|-------------|
| `MONITORING_ENABLED` | No | `true` | Enable monitoring |
| `METRICS_INTERVAL` | No | `30` | Metrics collection interval (seconds) |
| `HEALTH_CHECK_INTERVAL` | No | `60` | Health check interval (seconds) |
| `ALERT_COOLDOWN_MINUTES` | No | `5` | Alert cooldown period |

#### Database Configuration

| Variable | Required | Default | Description |
|----------|-----------|----------|-------------|
| `DATABASE_URL` | No | - | PostgreSQL connection string |
| `REDIS_URL` | No | - | Redis connection string |

#### Web UI Configuration

| Variable | Required | Default | Description |
|----------|-----------|----------|-------------|
| `WEB_UI_HOST` | No | `0.0.0.0` | Web UI bind address |
| `WEB_UI_PORT` | No | `8050` | Web UI port |
| `WEB_UI_DEBUG` | No | `false` | Enable debug mode |

### Configuration Files

#### Provider Configuration (`config/providers.yaml`)

```yaml
providers:
  openai:
    enabled: true
    api_key_env: OPENAI_API_KEY
    models:
      - gpt-4
      - gpt-4-turbo
      - gpt-3.5-turbo
    default_model: gpt-4
    rate_limit:
      requests_per_minute: 60
      tokens_per_minute: 90000

  chutes:
    enabled: true
    api_key_env: CHUTES_API_KEY
    base_url: https://api.chutes.ai
    models:
      - aa5ff190-f995-5edf-9331-ea8fc5734f3e
      - bb7ff291-g006-6feg-0442-fb9gd6845g4f
    default_model: aa5ff190-f995-5edf-9331-ea8fc5734f3e
    rate_limit:
      requests_per_minute: 100
      tokens_per_minute: 100000

monitoring:
  enabled: true
  metrics_retention_hours: 168  # 7 days
  health_check_interval: 60
  alert_rules:
    - name: "High Error Rate"
      condition: "error_rate > 10"
      severity: "error"
    - name: "Provider Down"
      condition: "status == 'unhealthy'"
      severity: "critical"
```

---

## Monitoring Setup

### 1. Enable Monitoring

```bash
# Set environment variable
export MONITORING_ENABLED=true

# Or in configuration file
echo "monitoring.enabled = true" >> config/monitoring.conf
```

### 2. Configure Alerts

#### Email Alerts

```python
# In your application startup
from tradingagents.monitoring import AlertManager, NotificationHandlers

alert_manager = AlertManager()

# Add email notification handler
email_config = {
    'host': 'smtp.gmail.com',
    'port': 587,
    'use_tls': True,
    'username': 'alerts@yourcompany.com',
    'password': 'your_app_password',
    'from': 'alerts@yourcompany.com',
    'to': ['admin@yourcompany.com', 'devops@yourcompany.com']
}

alert_manager.add_notification_handler(
    NotificationHandlers.email_notifier(email_config)
)
```

#### Webhook Alerts

```python
# Add Slack webhook
slack_webhook = 'https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK'
alert_manager.add_notification_handler(
    NotificationHandlers.webhook_notifier(slack_webhook)
)
```

### 3. Health Checks

```python
# Register provider health checks
from tradingagents.monitoring.health import HealthChecker

health_checker = HealthChecker()

# Register OpenAI provider
health_checker.register_provider(
    'openai',
    lambda: default_provider_health_check(openai_provider)
)

# Register Chutes.ai provider
health_checker.register_provider(
    'chutes',
    lambda: default_provider_health_check(chutes_provider)
)

# Start monitoring
await health_checker.start_monitoring()
```

---

## Security Configuration

### 1. API Key Security

```bash
# Use environment variables (recommended)
export OPENAI_API_KEY="sk-..."
export CHUTES_API_KEY="chutes-..."

# Or use encrypted configuration
python scripts/encrypt_config.py config/providers.yaml
```

### 2. Network Security

```nginx
# nginx.conf - SSL/TLS configuration
server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    
    location / {
        proxy_pass http://localhost:8050;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 3. Access Control

```yaml
# config/access.yaml
access_control:
  enabled: true
  allowed_ips:
    - 192.168.1.0/24
    - 10.0.0.0/8
  rate_limiting:
    requests_per_minute: 100
    burst_size: 20
  authentication:
    required: false
    method: "basic"
```

---

## Performance Optimization

### 1. Caching Configuration

```python
# Redis caching setup
import redis

redis_client = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)

# Configure provider caching
provider_registry.enable_caching(
    redis_client=redis_client,
    ttl_seconds=300  # 5 minutes
)
```

### 2. Connection Pooling

```python
# Database connection pool
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True
)
```

### 3. Resource Limits

```yaml
# config/resources.yaml
resources:
  max_concurrent_requests: 100
  request_timeout_seconds: 30
  memory_limit_mb: 2048
  cpu_limit_percent: 80
  
providers:
  openai:
    max_connections: 10
    timeout: 30
  chutes:
    max_connections: 15
    timeout: 45
```

---

## Backup and Recovery

### 1. Data Backup

```bash
#!/bin/bash
# backup.sh - Daily backup script

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backup/trading-agents"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup database
pg_dump trading_agents > $BACKUP_DIR/db_$DATE.sql

# Backup configuration
tar -czf $BACKUP_DIR/config_$DATE.tar.gz config/

# Backup logs (last 7 days)
find logs/ -name "*.log" -mtime -7 -exec cp {} $BACKUP_DIR/ \;

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

### 2. Recovery Procedures

```bash
#!/bin/bash
# restore.sh - Recovery script

BACKUP_FILE=$1

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 <backup_file>"
    exit 1
fi

# Stop services
sudo systemctl stop trading-agents

# Restore database
psql -d trading_agents < $BACKUP_FILE

# Restore configuration
tar -xzf $BACKUP_FILE -C /

# Start services
sudo systemctl start trading-agents
```

---

## Troubleshooting

### Common Issues

#### 1. Provider Connection Issues

```bash
# Check API key validity
curl -H "Authorization: Bearer $OPENAI_API_KEY" \
     https://api.openai.com/v1/models

curl -H "Authorization: Bearer $CHUTES_API_KEY" \
     https://api.chutes.ai/v1/models
```

#### 2. High Memory Usage

```bash
# Check memory usage
ps aux | grep python
top -p $(pgrep -f "python.*trading")

# Restart service if needed
sudo systemctl restart trading-agents
```

#### 3. Slow Response Times

```bash
# Check system resources
df -h
free -h
iostat 1 5

# Check network connectivity
ping -c 4 api.openai.com
ping -c 4 api.chutes.ai
```

### Log Analysis

```bash
# View application logs
tail -f /var/log/trading-agents/app.log

# Search for errors
grep ERROR /var/log/trading-agents/app.log | tail -20

# Monitor provider performance
grep "provider.*response_time" /var/log/trading-agents/app.log | tail -20
```

### Health Check Commands

```bash
# Check service status
sudo systemctl status trading-agents

# Check web UI
curl -f http://localhost:8050/health

# Check provider health
curl -f http://localhost:8050/api/health/providers
```

---

## Maintenance

### Regular Tasks

#### Daily

- Check system logs for errors
- Verify monitoring alerts are working
- Review performance metrics

#### Weekly

- Update security patches
- Review and rotate API keys
- Clean up old log files

#### Monthly

- Update application dependencies
- Review and optimize configuration
- Test backup and recovery procedures

### Updates and Upgrades

```bash
# Update application
git pull origin main
pip install -r requirements.txt --upgrade

# Restart services
sudo systemctl restart trading-agents

# Verify deployment
curl -f http://localhost:8050/health
```

---

## Support and Contact

### Documentation

- **User Guide:** [user-guide.md](user-guide.md)
- **API Documentation:** [api-documentation.md](api-documentation.md)
- **Troubleshooting FAQ:** [troubleshooting-faq.md](troubleshooting-faq.md)

### Support Channels

- **Issues:** [GitHub Issues](https://github.com/your-org/trading-agents/issues)
- **Discussions:** [GitHub Discussions](https://github.com/your-org/trading-agents/discussions)
- **Email:** support@yourcompany.com

### Emergency Contacts

- **Critical Issues:** emergency@yourcompany.com
- **Security Issues:** security@yourcompany.com

---

**Document Version:** 1.0  
**Last Updated:** 2025-10-26  
**Next Review:** 2025-11-26