# SmartVillages ARM64 Deployment

This directory is for an `aarch64` / `arm64` Ubuntu server. It keeps the project shape simple:

- Run MySQL, Redis, RabbitMQ, and Nacos with Docker Compose.
- Run the Spring Boot services with the host JDK 17 and project jars.
- Run the existing frontend Docker deployment from `SmartVillages-Web/`.

## 1. Install Runtime Packages

Run on Ubuntu 22.04 or 24.04 ARM64:

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg lsb-release tar unzip

sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu ${VERSION_CODENAME} stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

curl -fsSL https://packages.adoptium.net/artifactory/api/gpg/key/public | sudo tee /etc/apt/keyrings/adoptium.asc > /dev/null
echo "deb [signed-by=/etc/apt/keyrings/adoptium.asc] https://packages.adoptium.net/artifactory/deb ${VERSION_CODENAME} main" \
  | sudo tee /etc/apt/sources.list.d/adoptium.list > /dev/null

sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin temurin-17-jdk
sudo usermod -aG docker "$USER"
```

Log out and log back in after `usermod`, then verify:

```bash
docker version
docker compose version
java -version
uname -m
```

`uname -m` should print `aarch64`.

## 2. Start Infrastructure

From the repository root:

```bash
cp deploy/arm64/env.arm64.example deploy/arm64/.env

docker compose \
  --env-file deploy/arm64/.env \
  -f deploy/arm64/docker-compose.infra.yml \
  up -d

docker compose \
  --env-file deploy/arm64/.env \
  -f deploy/arm64/docker-compose.infra.yml \
  ps
```

The ports are bound to `127.0.0.1` by default because the backend is expected to run on the same server:

- MySQL: `3306`
- Redis: `6379`
- RabbitMQ: `5672`, management UI `15672`
- Nacos: `8848`, gRPC `9848`

If the Nacos image pull fails on your provider's ARM64 machine, install Nacos with the official Java package instead:

```bash
cd /tmp
curl -fL -o nacos-server-2.3.2.tar.gz https://github.com/alibaba/nacos/releases/download/2.3.2/nacos-server-2.3.2.tar.gz
sudo tar -xzf nacos-server-2.3.2.tar.gz -C /opt
sudo mv /opt/nacos /opt/nacos-2.3.2
sudo ln -sfn /opt/nacos-2.3.2 /opt/nacos
/opt/nacos/bin/startup.sh -m standalone
```

## 3. Configure Backend

The backend already reads `SmartVillages-Backend/.env`, so reuse the same values:

```bash
cp deploy/arm64/.env SmartVillages-Backend/.env
```

Edit `SmartVillages-Backend/.env` and replace the OSS placeholders before starting `media-service`.

## 4. Initialize MySQL

The SQL files are not mounted into the MySQL container automatically because this project has base tables, alter scripts, indexes, and demo data in the same folder. Import the base scripts explicitly after MySQL is healthy:

```bash
SQL_DIR=SmartVillages-Backend/service/src/main/resources/sql
set -a
. deploy/arm64/.env
set +a

docker exec -i smartvillages-mysql mysql -uroot -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" < "$SQL_DIR/auth.sql"
docker exec -i smartvillages-mysql mysql -uroot -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" < "$SQL_DIR/admin.sql"
docker exec -i smartvillages-mysql mysql -uroot -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" < "$SQL_DIR/feature.sql"
docker exec -i smartvillages-mysql mysql -uroot -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" < "$SQL_DIR/interaction.sql"
docker exec -i smartvillages-mysql mysql -uroot -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" < "$SQL_DIR/media.sql"
docker exec -i smartvillages-mysql mysql -uroot -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" < "$SQL_DIR/management.sql"
```

Optional scripts:

- `alter_media_audit.sql` and `alter_media_usage_remark.sql` are for existing databases.
- `add_indexes.sql` is for adding indexes after tables exist.
- `seed_bulk_200days.sql` is demo bulk data.


## 5. Build And Start Backend

```bash
cd SmartVillages-Backend
./mvnw clean package -DskipTests

java -jar auth-service/target/auth-service-0.0.1-SNAPSHOT.jar
java -jar business-service/target/business-service-0.0.1-SNAPSHOT.jar
java -jar media-service/target/media-service-0.0.1-SNAPSHOT.jar
java -jar admin-service/target/admin-service-0.0.1-SNAPSHOT.jar
java -jar gateway-service/target/gateway-service-0.0.1-SNAPSHOT.jar
```

For real server use, run each `java -jar` command in `systemd`, `tmux`, or `screen`. Start `gateway-service` last.

## 6. Start Frontend

The frontend already has an ARM64-friendly multi-stage Dockerfile using `node:22-alpine` and `nginx:1.27-alpine`.

```bash
cd SmartVillages-Web
docker compose -f docker-compose.prod.yml up -d --build
```

Open:

- Frontend: `http://SERVER_IP:8088`
- Backend gateway: `http://SERVER_IP:8090`
- Nacos console through SSH tunnel or local browser on the server: `http://127.0.0.1:8848/nacos`

## 7. Quick Checks

```bash
curl -I http://127.0.0.1:8848/nacos/
curl -I http://127.0.0.1:8090/actuator/health
curl -I http://127.0.0.1:8088/
docker logs smartvillages-mysql --tail=80
docker logs smartvillages-redis --tail=80
docker logs smartvillages-rabbitmq --tail=80
docker logs smartvillages-nacos --tail=120
```
