# Stage 1: Build dependencies
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci

# Stage 2: Production runtime environment
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY --from=builder /app/node_modules ./node_modules
COPY app.js ./

# Assign a non-root default user context
USER node
EXPOSE 3000

ENV PORT=3000
CMD ["node", "app.js"]
