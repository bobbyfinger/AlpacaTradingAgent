#!/bin/bash

# Production Deployment Script
# Chutes.ai LLM Provider Integration
# Version: 1.0.0

set -euo pipefail

# Configuration
DEPLOYMENT_ENV=${DEPLOYMENT_ENV:-production}
APP_NAME="trading-agents"
APP_DIR="/opt/${APP_NAME}"
BACKUP_DIR="/backup/${APP_NAME}"
LOG_DIR="/var/log/${APP_NAME}"
SERVICE_NAME="${APP_NAME}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        log_error "This script must be run as root"
        exit 1
    fi
}

# Validate environment
validate_environment() {
    log_info "Validating deployment environment..."
    
    # Check required environment variables
    required_vars=("OPENAI_API_KEY" "CHUTES_API_KEY")
    for var in "${required_vars[@]}"; do
        if [[ -z "${!var:-}" ]]; then
            log_error "Required environment variable $var is not set"
            exit 1
        fi
    done
    
    # Check system requirements
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 is not installed"
        exit 1
    fi
    
    python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    if [[ $(echo "$python_version < 3.9" | bc -l) -eq 1 ]]; then
        log_error "Python 3.9 or higher is required (found: $python_version)"
        exit 1
    fi
    
    log_success "Environment validation passed"
}

# Create backup
create_backup() {
    log_info "Creating backup..."
    
    backup_timestamp=$(date +%Y%m%d_%H%M%S)
    backup_path="${BACKUP_DIR}/backup_${backup_timestamp}"
    
    mkdir -p "$backup_path"
    
    # Backup current application if it exists
    if [[ -d "$APP_DIR" ]]; then
        log_info "Backing up current application..."
        cp -r "$APP_DIR" "${backup_path}/app"
    fi
    
    # Backup configuration
    if [[ -f "/etc/${APP_NAME}/config.yaml" ]]; then
        log_info "Backing up configuration..."
        cp "/etc/${APP_NAME}/config.yaml" "${backup_path}/config.yaml"
    fi
    
    # Backup database if configured
    if [[ -n "${DATABASE_URL:-}" ]]; then
        log_info "Backing up database..."
        pg_dump "${DATABASE_URL}" > "${backup_path}/database.sql" 2>/dev/null || log_warning "Database backup failed"
    fi
    
    log_success "Backup created at $backup_path"
}

# Install system dependencies
install_dependencies() {
    log_info "Installing system dependencies..."
    
    if command -v apt-get &> /dev/null; then
        # Ubuntu/Debian
        apt-get update
        apt-get install -y python3.9 python3.9-venv python3.9-dev
        apt-get install -y postgresql postgresql-contrib redis-server nginx
        apt-get install -y build-essential curl wget git
    elif command -v yum &> /dev/null; then
        # CentOS/RHEL
        yum update -y
        yum install -y python39 python39-devel
        yum install -y postgresql-server redis nginx
        yum install -y gcc gcc-c++ make curl wget git
    else
        log_error "Unsupported package manager"
        exit 1
    fi
    
    log_success "System dependencies installed"
}

# Create application user
create_user() {
    log_info "Creating application user..."
    
    if ! id "$APP_NAME" &>/dev/null; then
        useradd -r -s /bin/false -d "$APP_DIR" "$APP_NAME"
        log_success "User $APP_NAME created"
    else
        log_info "User $APP_NAME already exists"
    fi
}

# Setup application directory
setup_app_directory() {
    log_info "Setting up application directory..."
    
    # Create directories
    mkdir -p "$APP_DIR"
    mkdir -p "$LOG_DIR"
    mkdir -p "/etc/${APP_NAME}"
    mkdir -p "$BACKUP_DIR"
    
    # Set permissions
    chown -R "$APP_NAME:$APP_NAME" "$APP_DIR"
    chown -R "$APP_NAME:$APP_NAME" "$LOG_DIR"
    chown -R "$APP_NAME:$APP_NAME" "/etc/${APP_NAME}"
    
    log_success "Application directory setup complete"
}

# Deploy application
deploy_application() {
    log_info "Deploying application..."
    
    # Get current directory (script location)
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    SOURCE_DIR="$(dirname "$SCRIPT_DIR")"
    
    # Copy application files
    cp -r "$SOURCE_DIR"/* "$APP_DIR/"
    
    # Create virtual environment
    cd "$APP_DIR"
    sudo -u "$APP_NAME" python3.9 -m venv venv
    sudo -u "$APP_NAME" venv/bin/pip install --upgrade pip
    sudo -u "$APP_NAME" venv/bin/pip install -r requirements.txt
    
    # Set permissions
    chown -R "$APP_NAME:$APP_NAME" "$APP_DIR"
    chmod +x "$APP_DIR"/*.py
    
    log_success "Application deployed"
}

# Setup configuration
setup_configuration() {
    log_info "Setting up configuration..."
    
    # Create configuration file
    cat > "/etc/${APP_NAME}/config.yaml" << EOF
# Production Configuration
app:
  name: "$APP_NAME"
  environment: "$DEPLOYMENT_ENV"
  debug: false

providers:
  openai:
    enabled: true
    api_key_env: "OPENAI_API_KEY"
    models:
      - "gpt-4"
      - "gpt-4-turbo"
      - "gpt-3.5-turbo"
    default_model: "gpt-4"
    rate_limit:
      requests_per_minute: 60
      tokens_per_minute: 90000

  chutes:
    enabled: true
    api_key_env: "CHUTES_API_KEY"
    base_url: "https://api.chutes.ai"
    models:
      - "aa5ff190-f995-5edf-9331-ea8fc5734f3e"
      - "bb7ff291-g006-6feg-0442-fb9gd6845g4f"
    default_model: "aa5ff190-f995-5edf-9331-ea8fc5734f3e"
    rate_limit:
      requests_per_minute: 100
      tokens_per_minute: 100000

monitoring:
  enabled: true
  metrics_interval: 30
  health_check_interval: 60
  alert_cooldown_minutes: 5

web_ui:
  host: "0.0.0.0"
  port: 8050
  debug: false

logging:
  level: "INFO"
  file: "$LOG_DIR/app.log"
  max_size_mb: 100
  backup_count: 5
EOF

    chown "$APP_NAME:$APP_NAME" "/etc/${APP_NAME}/config.yaml"
    chmod 640 "/etc/${APP_NAME}/config.yaml"
    
    log_success "Configuration setup complete"
}

# Setup systemd service
setup_service() {
    log_info "Setting up systemd service..."
    
    cat > "/etc/systemd/system/${SERVICE_NAME}.service" << EOF
[Unit]
Description=Trading Agents with Chutes.ai Integration
After=network.target postgresql.service redis.service
Wants=postgresql.service redis.service

[Service]
Type=simple
User=$APP_NAME
Group=$APP_NAME
WorkingDirectory=$APP_DIR
Environment=PATH=$APP_DIR/venv/bin
Environment=OPENAI_API_KEY=${OPENAI_API_KEY}
Environment=CHUTES_API_KEY=${CHUTES_API_KEY}
Environment=DEPLOYMENT_ENV=${DEPLOYMENT_ENV}
ExecStart=$APP_DIR/venv/bin/python $APP_DIR/run_webui_dash.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=$APP_NAME

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=$APP_DIR $LOG_DIR /etc/${APP_NAME}

[Install]
WantedBy=multi-user.target
EOF

    # Reload systemd and enable service
    systemctl daemon-reload
    systemctl enable "$SERVICE_NAME"
    
    log_success "Systemd service setup complete"
}

# Setup nginx reverse proxy
setup_nginx() {
    log_info "Setting up nginx reverse proxy..."
    
    cat > "/etc/nginx/sites-available/${APP_NAME}" << EOF
server {
    listen 80;
    server_name _;
    
    # Redirect to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name _;
    
    # SSL Configuration
    ssl_certificate /etc/ssl/certs/${APP_NAME}.crt;
    ssl_certificate_key /etc/ssl/private/${APP_NAME}.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload";
    
    # Logging
    access_log /var/log/nginx/${APP_NAME}_access.log;
    error_log /var/log/nginx/${APP_NAME}_error.log;
    
    # Rate limiting
    limit_req_zone \$binary_remote_addr zone=api:10m rate=10r/s;
    limit_req zone=api burst=20 nodelay;
    
    # Proxy configuration
    location / {
        proxy_pass http://127.0.0.1:8050;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Forwarded-Host \$host;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # Buffer settings
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
    }
    
    # Health check endpoint
    location /health {
        proxy_pass http://127.0.0.1:8050/health;
        access_log off;
    }
    
    # Static files (if any)
    location /static/ {
        alias $APP_DIR/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
EOF

    # Enable site
    ln -sf "/etc/nginx/sites-available/${APP_NAME}" "/etc/nginx/sites-enabled/"
    
    # Test and reload nginx
    nginx -t && systemctl reload nginx
    
    log_success "Nginx configuration complete"
}

# Setup log rotation
setup_logrotate() {
    log_info "Setting up log rotation..."
    
    cat > "/etc/logrotate.d/${APP_NAME}" << EOF
$LOG_DIR/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 $APP_NAME $APP_NAME
    postrotate
        systemctl reload $SERVICE_NAME || true
    endscript
}
EOF

    log_success "Log rotation setup complete"
}

# Start services
start_services() {
    log_info "Starting services..."
    
    # Start and enable services
    systemctl start "$SERVICE_NAME"
    systemctl status "$SERVICE_NAME" --no-pager
    
    # Wait for service to be ready
    log_info "Waiting for service to be ready..."
    for i in {1..30}; do
        if curl -f http://127.0.0.1:8050/health &>/dev/null; then
            log_success "Service is ready"
            break
        fi
        sleep 2
    done
    
    if ! curl -f http://127.0.0.1:8050/health &>/dev/null; then
        log_error "Service failed to start properly"
        exit 1
    fi
}

# Run health checks
run_health_checks() {
    log_info "Running health checks..."
    
    # Check service status
    if ! systemctl is-active --quiet "$SERVICE_NAME"; then
        log_error "Service is not running"
        return 1
    fi
    
    # Check web UI
    if ! curl -f http://127.0.0.1:8050/health &>/dev/null; then
        log_error "Web UI health check failed"
        return 1
    fi
    
    # Check provider connectivity
    if ! sudo -u "$APP_NAME" "$APP_DIR/venv/bin/python" -c "
import os
import sys
sys.path.append('$APP_DIR')
from tradingagents.providers.registry import ProviderRegistry

try:
    registry = ProviderRegistry()
    providers = registry.list_providers()
    print(f'Available providers: {providers}')
    if 'openai' in providers and 'chutes' in providers:
        print('Provider health check passed')
    else:
        print('Provider health check failed')
        sys.exit(1)
except Exception as e:
    print(f'Provider health check error: {e}')
    sys.exit(1)
"; then
        log_error "Provider health check failed"
        return 1
    fi
    
    log_success "All health checks passed"
}

# Cleanup function
cleanup() {
    log_info "Cleaning up..."
    # Remove any temporary files
    rm -f /tmp/deploy_*
}

# Main deployment function
main() {
    log_info "Starting deployment of $APP_NAME to $DEPLOYMENT_ENV environment"
    
    # Trap cleanup
    trap cleanup EXIT
    
    # Run deployment steps
    check_root
    validate_environment
    create_backup
    install_dependencies
    create_user
    setup_app_directory
    deploy_application
    setup_configuration
    setup_service
    setup_nginx
    setup_logrotate
    start_services
    run_health_checks
    
    log_success "Deployment completed successfully!"
    log_info "Application is available at: http://$(hostname -f | cut -d' ' -f1)"
    log_info "Health check endpoint: http://$(hostname -f | cut -d' ' -f1)/health"
}

# Script usage
usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -e, --environment ENV    Deployment environment (default: production)"
    echo "  -h, --help             Show this help message"
    echo ""
    echo "Environment Variables:"
    echo "  OPENAI_API_KEY          OpenAI API key (required)"
    echo "  CHUTES_API_KEY          Chutes.ai API key (required)"
    echo "  DATABASE_URL            Database connection string (optional)"
    echo ""
    echo "Examples:"
    echo "  $0 -e production"
    echo "  OPENAI_API_KEY=sk-... CHUTES_API_KEY=chutes-... $0"
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -e|--environment)
            DEPLOYMENT_ENV="$2"
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            log_error "Unknown option: $1"
            usage
            exit 1
            ;;
    esac
done

# Run main function
main "$@"