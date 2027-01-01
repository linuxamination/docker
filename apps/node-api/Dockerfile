# Stage 1: Build dependencies and compile assets
FROM node:20.11.0-alpine3.19 AS builder

WORKDIR /usr/src/app

# Install native build tools if required by native dependencies (e.g., node-gyp)
RUN apk add --no-cache python3 make g++

# Copy package specifications for layer caching
COPY package*.json ./

# Install all dependencies (including devDependencies for building)
RUN npm ci

# Copy application source code
COPY . .

# Build application (if applicable, e.g., TypeScript compilation)
# RUN npm run build

# Stage 2: Prune devDependencies and setup production environment
FROM node:20.11.0-alpine3.19 AS pruner

WORKDIR /usr/src/app

COPY package*.json ./

# Install only production dependencies to minimize attack surface and image size
RUN npm ci --omit=dev --ignore-scripts

# Stage 3: Final Production Image
FROM node:20.11.0-alpine3.19 AS runner

# Install dumb-init for proper PID 1 signal handling and zombie process reaping
RUN apk add --no-cache dumb-init=1.2.5-r2

# Create a non-privileged system user and group for security (least privilege)
RUN addgroup -g 1001 -S nodejs && \
    adduser -u 1001 -S nodejs -G nodejs

WORKDIR /usr/src/app

# Copy pruned production node_modules from pruner stage
COPY --chown=nodejs:nodejs --from=pruner /usr/src/app/node_modules ./node_modules

# Copy application source code from builder stage
COPY --chown=nodejs:nodejs --from=builder /usr/src/app/package.json ./package.json
COPY --chown=nodejs:nodejs --from=builder /usr/src/app/src ./src

# Set environment variables for production runtime
ENV NODE_ENV=production
ENV PORT=3000

# Switch to non-root user
USER nodejs

EXPOSE 3000

# Implement container healthcheck hitting the application health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:3000/health || exit 1

# Use dumb-init as entrypoint to properly forward signals (SIGTERM, SIGINT) to Node.js
ENTRYPOINT ["dumb-init", "--"]

# Start the Node.js application
CMD ["node", "src/index.js"]
