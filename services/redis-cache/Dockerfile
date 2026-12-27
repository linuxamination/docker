# syntax=docker/dockerfile:1.7

# Stage 1: Build/Configuration preparation stage for security and reproducibility
FROM redis:7.2.4-alpine@sha256:4d603a1ee6d6103362a98f1f50a9960ff12e8486008ee6c36cf74a36f54dca23 AS builder

# Create a dedicated configuration directory
RUN mkdir -p /etc/redis

# Generate a secure redis.conf with persistence, security, and hardening defaults
RUN cat << 'EOF' > /etc/redis/redis.conf
# Network & Security
bind 0.0.0.0
protected-mode yes
port 6379
tcp-backlog 511
timeout 0
tcp-keepalive 300

# General
daemonize no
supervised no
pidfile /var/run/redis_6379.pid
loglevel notice
logfile ""
databases 16
always-show-logo no

# Persistence (RDB + AOF enabled for durability)
save 900 1
save 300 10
save 60 10000
stop-writes-on-bgsave-error yes
rdbcompression yes
rdbchecksum yes
dbfilename dump.rdb
dir /data

appendonly yes
appendfilename "appendonly.aof"
appendfsync everysec
no-appendfsync-on-rewrite no
auto-aof-rewrite-percentage 100
auto-aof-rewrite-min-size 64mb
aof-load-truncated yes
aof-use-rdb-preamble yes

# Limits & Memory Management
# Adjust maxmemory based on target infrastructure (e.g., 2gb)
maxmemory 2gb
maxmemory-policy allkeys-lru

# Security Hardening: Disable dangerous commands
rename-command FLUSHDB ""
rename-command FLUSHALL ""
rename-command DEBUG ""
rename-command CONFIG ""
EOF

# Stage 2: Runtime Production Image
FROM redis:7.2.4-alpine@sha256:4d603a1ee6d6103362a98f1f50a9960ff12e8486008ee6c36cf74a36f54dca23

LABEL maintainer="SRE DevOps Team <sre@example.com>"
LABEL org.opencontainers.image.title="Hardened Redis Cache"
LABEL org.opencontainers.image.description="Production-ready Redis image with strict security hardening and persistence"
LABEL org.opencontainers.image.version="7.2.4"

# Install curl for healthcheck capabilities
RUN apk add --no-cache curl=~8

# Create a non-root system user and group for Redis execution (Least Privilege principle)
# Note: The official redis image creates a 'redis' user/group, but we ensure proper permissions on directories.
RUN mkdir -p /data && \
    chown -R redis:redis /data && \
    chmod 700 /data

# Copy hardened configuration from builder stage
COPY --from=builder --chown=redis:redis /etc/redis/redis.conf /etc/redis/redis.conf

# Expose Redis port
EXPOSE 6379

# Drop privileges to non-root user
USER redis

# Set working directory
WORKDIR /data

# Robust healthcheck using redis-cli ping
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD redis-cli ping | grep -q PONG || exit 1

# Define volume for persistent data storage
VOLUME ["/data"]

# Start Redis with the hardened configuration file
ENTRYPOINT ["redis-server", "/etc/redis/redis.conf"]
