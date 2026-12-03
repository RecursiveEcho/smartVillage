# SmartVillages

智慧乡村综合管理系统：Spring Boot 微服务后端、Vue 3 前端，以及开发中的 LangChain 村民咨询助手。

## 一键启动

安装 Docker Desktop，在仓库根目录运行：

```bash
./start.command
```

macOS 也可以双击 `start.command`。首次联网构建，之后复用镜像；等待全部服务健康后显示入口。

- 前端：<http://localhost:8088>
- 网关：<http://localhost:8090>
- 演示账号：`admin`、`cadre_wang`、`villager_zhang`，密码均为 `123456`。
- 停止并保留数据：`./stop.command`
- 修改 Java/Vue 后重建：`./start.command --build`
- 查看状态：`docker compose ps`
- 查看日志：`docker compose logs --tail=100 business-service`

Compose 启动 MySQL、Redis、RabbitMQ、Nacos、四个业务服务、网关和前端，使用独立本地数据卷与演示数据，不覆盖原有数据库。首次导入包含公告的 11 张表。

端口、OSS、数据保留和排错统一查看 [本地部署说明](deploy/local/README.md)。上传文件需要真实 OSS 配置；SQL 中示例图片地址不代表图片已存在。

## 目录

| 目录 | 内容 |
| --- | --- |
| `SmartVillages-Backend/` | Java 源码、测试、SQL，auth/business/media/admin 四个服务与 gateway |
| `SmartVillages-Web/` | Vue 3 + Vite 前端 |
| `SmartVillages-Agent/` | Python / LangChain 练习与咨询助手，尚未并入一键启动 |
| `deploy/local/` | 本地 Compose 的构建、Nginx、MySQL 配置与唯一详细启动说明 |
| `deploy/arm64/` | 历史 ARM64 服务器部署配置，本地开发不用它 |

业务入口：浏览器 `/api` -> Nginx -> Gateway -> 业务服务；服务之间通过 Nacos 发现与 Feign 调用。

## 开发与学习

- [AGENTS.md](AGENTS.md)：Agent MVP 范围、用户与 AI 分工、教学流程。
- [接口文档](SmartVillages-Backend/docs/api/README.md)：按业务模块查看接口；细节以当前代码和 OpenAPI 为准。
- [公告缓存一致性记录](SmartVillages-Backend/docs/announcement-cache-consistency.md)、[Redis 不可用边界](SmartVillages-Backend/docs/redis-unavailable-boundary.md)：保留的专项测试证据。
- [5 分钟演示脚本](docs/interview/demo-script.md)、[简历与面试故事](docs/interview/resume-and-stories.md)：投递前自跑与口述边界。

本地依赖已从仓库目录清理，需要脱离 Docker 开发时再恢复：

```bash
cd SmartVillages-Web
npm ci
npm run dev
```

Agent 的虚拟环境已清理，源码、`.env`、`uv.lock`、学习素材和 Chroma 数据保留。安装 uv 后恢复并运行：

```bash
cd SmartVillages-Agent
uv sync --locked
uv run uvicorn app:app --reload --port 8000
```

Agent 还需要 `.env` 中的模型配置，当前实现与后续 MVP 不等同；恢复虚拟环境会重新占用数百 MB 空间。

启动 Java 后端后，先同步已发布公告，再启动 Agent：

```bash
cd SmartVillages-Agent
uv run python sync_announcements.py
uv run uvicorn app:app --reload --port 8000
```

公告回答链路是：Chroma 召回候选公告 -> Java 接口核验当前状态和正文 -> 模型依据核验结果回答。

## 清理说明

2026-09-20 清理了项目内 Maven 缓存、Java 构建产物、旧日志、前端依赖和构建产物、Python 虚拟环境及解析输出。独立的 TrendRadar 项目经确认移出。重复开发手册、旧运行手册、项目回顾、简历/申报草稿及文档生成脚本移到废纸篓，可恢复。

保留 Git 历史、源码、测试、密钥配置、SQL、向量数据和必要接口文档。移到废纸篓只减少项目目录体积，未永久释放整机磁盘；Docker 镜像、构建缓存和数据卷仍单独占用空间。
