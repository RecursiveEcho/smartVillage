FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /workspace
COPY . .
RUN --mount=type=cache,target=/root/.m2 mvn -B -ntp -Dmaven.test.skip=true package

FROM eclipse-temurin:17-jre-jammy
WORKDIR /app
COPY --from=build /workspace/auth-service/target/auth-service-0.0.1-SNAPSHOT.jar /app/auth-service.jar
COPY --from=build /workspace/business-service/target/business-service-0.0.1-SNAPSHOT.jar /app/business-service.jar
COPY --from=build /workspace/media-service/target/media-service-0.0.1-SNAPSHOT.jar /app/media-service.jar
COPY --from=build /workspace/admin-service/target/admin-service-0.0.1-SNAPSHOT.jar /app/admin-service.jar
COPY --from=build /workspace/gateway-service/target/gateway-service-0.0.1-SNAPSHOT.jar /app/gateway-service.jar
ENTRYPOINT ["sh", "-c", "exec java -jar /app/${SERVICE_NAME:?SERVICE_NAME is required}.jar"]
