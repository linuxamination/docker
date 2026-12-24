# Stage 1: Build Nginx from source with required modules or configuration preparation
FROM alpine:3.19 AS builder

# Explicit versioning and arguments
ARG NGINX_VERSION=1.25.4
ARG PCRE_VERSION=8.45
ARG ZLIB_VERSION=1.3.1
ARG OPENSSL_VERSION=3.2.1

# Install build dependencies
RUN apk add --no-cache \
    build-base \
    ca-certificates \
    curl \
    gd-dev \
    geoip-dev \
    libxslt-dev \
    linux-headers \
    openssl-dev \
    pcre-dev \
    zlib-dev

WORKDIR /usr/src

# Download and extract Nginx and dependencies
RUN curl -sSL https://nginx.org/download/nginx-${NGINX_VERSION}.tar.gz | tar xz \
    && curl -sSL https://sourceforge.net/projects/pcre/files/pcre/${PCRE_VERSION}/pcre-${PCRE_VERSION}.tar.gz/download | tar xz \
    && curl -sSL https://www.zlib.net/zlib-${ZLIB_VERSION}.tar.gz | tar xz \
    && curl -sSL https://www.openssl.org/source/openssl-${OPENSSL_VERSION}.tar.gz | tar xz

# Configure and compile Nginx with security and performance hardening flags
WORKDIR /usr/src/nginx-${NGINX_VERSION}
RUN ./configure \
    --prefix=/etc/nginx \
    --sbin-path=/usr/sbin/nginx \
    --modules-path=/usr/lib/nginx/modules \
    --conf-path=/etc/nginx/nginx.conf \
    --error-log-path=/var/log/nginx/error.log \
    --http-log-path=/var/log/nginx/access.log \
    --pid-path=/var/run/nginx.pid \
    --lock-path=/var/run/nginx.lock \
    --http-client-body-temp-path=/var/cache/nginx/client_temp \
    --http-proxy-temp-path=/var/cache/nginx/proxy_temp \
    --http-fastcgi-temp-path=/var/cache/nginx/fastcgi_temp \
    --http-uwsgi-temp-path=/var/cache/nginx/uwsgi_temp \
    --http-scgi-temp-path=/var/cache/nginx/scgi_temp \
    --user=nginx \
    --group=nginx \
    --with-http_ssl_module \
    --with-http_realip_module \
    --with-http_addition_module \
    --with-http_sub_module \
    --with-http_dav_module \
    --with-http_flv_module \
    --with-http_mp4_module \
    --with-http_gunzip_module \
    --with-http_gzip_static_module \
    --with-http_random_index_module \
    --with-http_secure_link_module \
    --with-http_stub_status_module \
    --with-http_auth_request_module \
    --with-http_xslt_module=dynamic \
    --with-http_image_filter_module=dynamic \
    --with-http_geoip_module=dynamic \
    --with-threads \
    --with-stream \
    --with-stream_ssl_module \
    --with-stream_ssl_preread_module \
    --with-http_slice_module \
    --with-file-aio \
    --with-http_v2_module \
    --with-http_v3_module \
    --with-openssl=/usr/src/openssl-${OPENSSL_VERSION} \
    --with-pcre=/usr/src/pcre-${PCRE_VERSION} \
    --with-zlib=/usr/src/zlib-${ZLIB_VERSION} \
    --with-cc-opt='-O3 -fstack-protector-strong -D_FORTIFY_SOURCE=2 -piE' \
    --with-ld-opt='-Wl,-z,relro -Wl,-z,now' \
    && make -j$(nproc) \
    && make install

# Stage 2: Runtime Environment (Minimalist & Non-Root)
FROM alpine:3.19 AS runtime

# Install runtime dependencies required by Nginx modules and system utilities
RUN apk add --no-cache \
    ca-certificates \
    pcre \
    zlib \
    openssl \
    curl \
    tzdata

# Create dedicated unprivileged user and group for Nginx
RUN addgroup -g 101 -S nginx \
    && adduser -S -D -H -u 101 -h /var/cache/nginx -s /sbin/nologin -G nginx -g nginx nginx

# Copy compiled Nginx binaries and configurations from builder stage
COPY --from=builder /usr/sbin/nginx /usr/sbin/nginx
COPY --from=builder /etc/nginx /etc/nginx

# Create required directories, adjust permissions for non-root runtime execution
RUN mkdir -p /var/cache/nginx \
             /var/log/nginx \
             /var/run \
    && chown -R nginx:nginx /var/cache/nginx \
                            /var/log/nginx \
                            /etc/nginx \
                            /var/run \
    && chmod -R 755 /etc/nginx \
    && touch /var/run/nginx.pid \
    && chown nginx:nginx /var/run/nginx.pid

# Drop root privileges and switch to non-root user
USER nginx:nginx

# Expose standard reverse proxy ports (privileged ports < 1024 require capabilities or higher ports; 
# using 8080/8443 for non-root execution best practices)
EXPOSE 8080 8443

# Health check configuration to monitor container health status
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Start Nginx in the foreground
CMD ["nginx", "-g", "daemon off;"]
