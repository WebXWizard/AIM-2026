# Use lightweight Node 18 Alpine image
FROM node:18-alpine

# Set working directory inside container
WORKDIR /app

# Copy package manifests and install production dependencies
COPY package*.json ./
RUN npm install --only=production

# Copy application source code
COPY . .

# Expose backend port
EXPOSE 5000

# Run Express server
CMD ["node", "server.js"]
