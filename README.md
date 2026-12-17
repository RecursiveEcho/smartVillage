# SmartVillages · 智慧乡村服务平台

村民发现村口路灯不亮，可以在线提交工单、跟踪处理进度。村干部受理后填写处理说明，维修完成后办结。村民还可以查阅村务公告，或向公告助手提问，沿回答中的引用查看原文。

**Java 17 · Spring Boot · Spring Cloud · MySQL · Redis · RabbitMQ · Vue 3**

[体验工单流程](#本地体验) · [后端接口](SmartVillages-Backend/docs/api/README.md) · [公告助手](#公告助手) · [部署说明](deploy/local/README.md)

## 后端设计

| 业务问题 | 处理方式 | 源码与验证 |
| --- | --- | --- |
| 两名干部同时受理一张工单怎么办？ | 按工单 ID 获取受理锁，拿到锁后再检查待受理状态。办结时校验工单处于处理中，且操作人是原受理人。 | [工单服务](SmartVillages-Backend/management/src/main/java/com/backend/management/service/impl/VillageServiceTicketServiceImpl.java) · [异常释放锁测试](SmartVillages-Backend/management/src/test/java/com/backend/management/service/impl/VillageServiceTicketServiceImplTest.java) |
| 公告刚修改，为什么还能读到旧内容？ | 事务提交前清缓存，并发请求可能把旧数据写回 Redis。修改公告或更新状态时，在 Spring 的 `afterCommit` 回调中删除详情缓存、递增列表缓存版本。 | [公告服务](SmartVillages-Backend/announcement/src/main/java/com/backend/announcement/service/impl/AnnouncementServiceImpl.java) · [提交与回滚测试](SmartVillages-Backend/docs/announcement-cache-consistency.md) |
| 上传的文件如何关联到不同业务？ | 业务服务通过 RabbitMQ 接收媒体绑定消息，按目标类型选择处理器。遇到不支持的类型或业务异常时，拒绝消息并禁止原队列重投。 | [消息消费](SmartVillages-Backend/business-service/src/main/java/com/backend/business/mq/BusinessMediaBindMqConsumer.java) · [队列配置](SmartVillages-Backend/business-service/src/main/java/com/backend/business/config/BusinessMediaBindRabbitMqConfig.java) |

**请求路径**　[Vue 3 前端](SmartVillages-Web/) → Nginx `/api` → [Spring Cloud Gateway](SmartVillages-Backend/gateway-service/) → 认证、业务、媒体或管理服务。服务通过 Nacos 发现彼此，使用 OpenFeign 调用。

**缓存故障边界**　通用缓存组件首次读取 Redis 时如果连接失败，会直接抛出异常，当前请求不会自动回源 MySQL。[故障测试记录](SmartVillages-Backend/docs/redis-unavailable-boundary.md)

## 公告助手

假设停水公告已改期，向量库里还保留着旧时间。助手如何判断应该引用哪一版？

1. [同步脚本](SmartVillages-Agent/sync_announcements.py)将已发布公告写入 Chroma。提问时，[检索模块](SmartVillages-Agent/rag_service.py)按语义找出候选公告。
2. [LangChain 工具](SmartVillages-Agent/tool_calling_demo.py)按公告 ID 请求 Java 详情接口，跳过未发布或核验失败的候选，使用接口返回的正文作为回答依据。
3. [FastAPI 接口](SmartVillages-Agent/app.py)通过 `POST /ai/chat` 返回回答和引用来源。新增公告仍需同步后才能被检索到。

## 本地体验

安装 Docker Desktop 或 Docker Engine 与 Compose 2.24+。在仓库根目录执行以下命令。首次启动需要联网构建镜像，体验工单流程无需模型密钥。

```bash
# Compose 要求此文件存在。仅在缺失时提取示例配置，保留已有配置。
if [ ! -f deploy/local/runtime.env ]; then
  grep '^OSS_' SmartVillages-Backend/env.example > deploy/local/runtime.env
fi
./start.command
```

打开 [本地前端](http://localhost:8088)，以下演示账号的本地密码均为 `123456`。

| 登录账号 | 操作 | 预期结果 |
| --- | --- | --- |
| 村民 `villager_zhang` | 在「我的工单」提交「村口路灯不亮」，补充地点与故障描述 | 工单显示「待受理」 |
| 村干部 `cadre_wang` | 在「工单管理」找到该工单，填写受理说明，受理后再办结 | 状态从「处理中」变为「已完成」 |
| 村民 `villager_zhang` | 重新登录，打开刚才的工单 | 查看办结状态 |

管理员账号为 `admin`。演示配置仅供本地使用，文件上传需要另配 OSS。请勿提交本地密钥。

- [网关](http://localhost:8090) · [端口、数据与排障](deploy/local/README.md) · [Compose 配置](compose.yaml)
- 查看状态用 `docker compose ps`，查看业务日志用 `docker compose logs --tail=100 business-service`。
- 修改 Java 或 Vue 后运行 `./start.command --build`，停止服务用 `./stop.command`。

<details>
<summary>可选 · 启用公告助手</summary>

先启动 Java 服务，安装 uv，参照[模型配置示例](SmartVillages-Agent/.env.example)在 `SmartVillages-Agent/.env` 中配置 DashScope 向量模型、支持 Responses API 的对话模型与后端地址。同步和问答会调用外部模型服务，可能产生费用。

```bash
cd SmartVillages-Agent
uv sync --locked
uv run python sync_announcements.py
cd ..
./start.command
```

启动脚本检测到 `SmartVillages-Agent/.venv/bin/python` 后会尝试启动助手。打开 [FastAPI 文档](http://localhost:8000/docs)，用 `POST /ai/chat` 提交问题，例如 `{"message":"最近有哪些村务公告？"}`，查看 `answer` 和 `sources`。

</details>

<details>
<summary>开发 · 单独运行 Web 前端</summary>

```bash
cd SmartVillages-Web
npm ci
npm run dev
```

</details>
