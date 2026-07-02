# --- Build Stage ---
FROM node:20-slim AS builder
WORKDIR /app

# Install dependencies
COPY package.json ./
RUN npm install

# Copy code and build production assets
COPY . .
RUN npm run build

# --- Serve Stage ---
FROM nginx:alpine
# Copy compiled assets to Nginx default folder
COPY --from=builder /app/dist /usr/share/nginx/html

# Expose Nginx port
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
