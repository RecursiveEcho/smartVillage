# 本地一键启动

在仓库根目录运行 `./start.command`，macOS 也可以双击。首次需要联网下载镜像与依赖；后续使用已有镜像。改过 Java 或 Vue 源码后运行 `./start.command --build`。

要求 Docker Desktop / Docker Engine 和 Compose 2.24+，建议为 Docker 分配至少 6 GB 内存。无需本机 JDK、Maven、Node 或分别启动五个 Java 服务。

## 入口

| 用途 | 地址 |
| --- | --- |
| 前端 | http://localhost:8088 |
| 网关 | http://localhost:8090 |
| MySQL | 127.0.0.1:13306 / smartVillage |
| Redis | 127.0.0.1:16379 |
| RabbitMQ | 127.0.0.1:25672 |
| RabbitMQ 管理台 | http://localhost:25673 |
| Nacos | http://localhost:18848/nacos |

MySQL 普通用户、RabbitMQ 用户均为 `smartvillages`，本地默认密码均为 `smartvillages_local`；Redis 默认密码相同。MySQL root 默认密码为 `smartvillages_local_root`。这些仅用于绑定到本机的开发环境。

默认使用独立的 `smartvillages-local` Compose 项目、网络及数据卷，不复用本机 MySQL，也不覆盖旧 Docker 数据。首次从已有 SQL 初始化演示库，包括公告表；已有数据卷重启时不会重复初始化。不自动导入历史 alter 脚本或大批量种子脚本。

演示账号：`admin`、`cadre_wang`、`villager_zhang`，密码均为 `123456`。SQL 中部分图片是示例 URL，数据库初始化不会生成对应的图片文件。

## 配置与数据

- Java 服务读取已有 `SmartVillages-Backend/.env` 中的 OSS 配置，但数据库、Redis、RabbitMQ、Nacos 地址由 Compose 统一覆盖为容器地址。
- 未配置 OSS 时仅提供本地启动占位值，上传不可用；需在后端 `.env` 中配置真实 OSS 才能验证上传功能。占位地址不会发送文件到真实云端。
- Nacos 仅作为服务发现使用，关闭远程配置读取，避免依赖未导入的配置。容器间通过服务名访问，不通过宿主机映射端口。
- 前端统一以 `/api` 请求网关，本地 Nginx 仅代理这个前缀；公告详情、管理页面等刷新时仍返回 Vue 页面。MySQL 客户端显式使用 utf8mb4 导入种子数据，避免中文乱码。
- `SV_WEB_PORT`、`SV_GATEWAY_PORT`、`SV_MYSQL_PORT`、`SV_REDIS_PORT`、`SV_MQ_PORT`、`SV_MQ_UI_PORT`、`SV_NACOS_PORT` 可通过 shell 环境变量调整端口。例如 `SV_WEB_PORT=18088 ./start.command`。
- `SV_DB_PASSWORD`、`SV_DB_ROOT_PASSWORD`、`SV_REDIS_PASSWORD`、`SV_MQ_PASSWORD` 可调整本地凭据。数据库和 RabbitMQ 初始化后修改变量不会自动修改已有账户密码。
- `SmartVillages-Agent` 保留为用户自己开发的独立学习模块；当前一键启动提供它将要对接的业务系统，不代写或自动执行 Agent 核心功能。

## 日常命令

```bash
./start.command
./start.command --build
./stop.command
docker compose ps
docker compose logs --tail=100 business-service
```

`stop.command` 只停止本项目，不删除容器数据。`docker compose down` 删除本项目容器和网络但保留卷；不要为了排查启动问题执行 `down -v`，它会删除数据库等持久化数据。

健康检查按数据库初始化、中间件、业务服务、网关、前端的顺序等待。启动失败脚本返回非零并列出状态，不将容器已创建当作启动成功。Java 服务检查 HTTP 接口，网关检查 actuator；业务登录和查询仍需单独验收。

Docker 标准输出日志每个容器限制为 3 个 10 MB 文件。镜像、构建缓存和数据卷仍占用 Docker 磁盘；项目目录变小不代表整机占用同比减少。不要使用全局 `docker system prune --volumes` 清理本项目。
