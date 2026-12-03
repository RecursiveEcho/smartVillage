# SmartVillages 5 分钟演示脚本

投递 / 面试前按顺序自跑一遍。账号见根目录 [README.md](../../README.md)：`admin` / `cadre_wang` / `villager_zhang`，密码均为 `123456`。

## 0. 启动（约 1～2 分钟，首次更久）

```bash
./start.command
```

- 前端：http://localhost:8088
- 网关：http://localhost:8090
- 卡住时：`docker compose ps`、`docker compose logs --tail=100 business-service`

## 1. 村民：看公告 + 提单（约 1 分钟）

1. 登录 `villager_zhang`
2. 首页看热门公告 → 进入公告详情，说明「公开读侧有数据」
3. 进入「我的工单」→「提交工单」，填标题与描述并提交
4. 打开刚提交的工单详情，确认状态为「待受理」

**口述一句：** 村民侧能查公开信息、能提交民生工单。

## 2. 干部：受理 → 办结（约 2 分钟）——产品闭环重点

1. 退出，登录 `cadre_wang`
2. 打开「工单管理」，找到刚才那条「待受理」工单
3. 点「查看」：看到标题、描述、联系方式等详情（不再是「功能开发中」）
4. 点「受理」，填写受理说明，确认后状态变为「处理中」
5. 再点「办结」，确认后状态变为「已完成」
6. （可选）对处理中工单点「关闭」，演示干部侧关闭

**口述一句：** 提交 → 受理 → 办结是一条完整业务闭环；后端接口原先就有，前端把详情和办结接上了。

## 3. 管理员一带而过（约 30 秒）

1. 登录 `admin` → 「用户管理」扫一眼增删改查能力即可  
2. 不要展开讲「完整后台治理」——管理面目前偏薄

## 4. 工程亮点口头锚点（穿插 30 秒，不必现场改库）

- **Redis 缓存：** 公告详情/列表有缓存；写操作在事务 `afterCommit` 后失效详情并提升列表版本号（见 `SmartVillages-Backend/docs/announcement-cache-consistency.md`）。
- **部署：** Docker Compose 一键起 MySQL / Redis / MQ / Nacos / 多服务 / 前端。
- **边界诚实：** 模块化多服务 + 共享库表，不是独立领域微服务；密码仍为演示级 MD5；网关主要做路由。

## 5. Agent 可选加戏（另开终端，约 2 分钟）

未并入 `./start.command`，需要模型密钥与已发布公告。

```bash
cd SmartVillages-Agent
uv sync --locked
uv run python sync_announcements.py
uv run uvicorn app:app --reload --port 8000
```

1. `POST /ai/chat` 问一条与已发布公告相关的问题，应有回答与来源  
2. 干部端下架该公告，**不要**重新 sync，再问同一问题 → 应拒答或不再依据旧正文  

**简历定位：** 附加亮点，不是主项目标题。细节见 [resume-and-stories.md](./resume-and-stories.md)。

## 验收清单

- [ ] 一键启动后三个角色都能登录  
- [ ] 村民提单 → 干部查看/受理/办结，状态变化可见  
- [ ] 能不看稿讲清：业务闭环 + 缓存故事边界 +（可选）Agent 核验  
- [ ] 已知卡点已记下（如 OSS 示例图 404、审核 UI 未做）

## 已知半闭环（演示时主动说明即可）

- 公告「提交审核」后的管理员审核 UI 尚未接；公开侧演示依赖种子/已发布数据  
- Agent 无 Web 入口、未进 Compose  
