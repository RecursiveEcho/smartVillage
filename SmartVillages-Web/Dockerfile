FROM node:22-alpine AS build

ARG VITE_API_BASE_URL=/

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN VITE_API_BASE_URL="${VITE_API_BASE_URL}" npm run build

FROM nginx:1.27-alpine

COPY docker/nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
