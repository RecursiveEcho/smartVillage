# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **面试官与作品集评审者（核心评估场景）**：在桌面端浏览器中进行 5 分钟演示评估，关注系统第一眼专业度、后端真实能力覆盖，以及“公开展示 -> 村民提单 -> 干部受理办结 -> AI 公告核验问答”全链路闭环是否可跑通。
- **村民（`VILLAGER`）**：在手机端与桌面端浏览通知公告、村务公开、乡村风采，提交并追踪民生工单、发表互动留言，以及通过 AI 助手用自然语言查询当前有效的公告与政策信息。
- **村干部（`CADRE`）**：在桌面端高频处理村务工作台，负责公告发布/编辑/审核/下架、工单受理/办结/关闭、留言回复，以及人口台账、房屋土地台账、党建组织、公示事项、乡村风采和媒体资源管理。
- **系统管理员（`ADMIN`）**：在桌面端负责用户管理、创建村干部账号及账号启停状态控制。

## Product Purpose

智慧乡村综合管理系统（SmartVillages），打通“公共信息公开 + 村民民生办事 + 村干部基层治理台账 + AI 公告实时核验咨询”四条业务链路。当前首要目标是在面试与作品集展示场景下提供一眼可信、完整可演示的前端体验，同时兼顾真实的基层日常治理流程。

成功标准：
- 访客在公开门户首屏即可理解系统能力与角色闭环，并可直接体验公告查询、AI 咨询入口与办事导流。
- 三个演示角色（`villager_zhang`、`cadre_wang`、`admin`，密码 `123456`）及访客均能顺畅操作全部后端已提供接口。
- 前端完整补齐 AI 村民咨询助手 Web 入口，支持多轮追问、公告来源跳转与服务离线时的明确降级反馈。

## Positioning

区别于常规静态政务页面或单一 CRUD 后台，SmartVillages 将**四角色基层治理闭环**（访客/村民/村干部/管理员，覆盖后端 11 个业务模块）与**基于实时后端核验的 AI 公告问答**（Chroma 向量召回 + 实时回调 Java 后端核验公告发布状态与最新正文，避免过期缓存误答）整合在一个可一键启动的全栈系统中。

## Operating Context

- 访问环境：桌面端与移动端现代浏览器。
- 本地运行方式：仓库根目录 `./start.command`（Docker Compose 启动前端 `http://localhost:8088` 与网关 `http://localhost:8090`），或进入 `SmartVillages-Web/` 运行 Vite 开发服务器（通过代理转发后端接口）。
- AI 服务运行方式：`SmartVillages-Agent/` 独立 FastAPI 服务（默认 `http://127.0.0.1:8000`，提供 `GET /health` 与 `POST /ai/chat`），尚未并入 Docker Compose；前端需兼容 AI 服务在线问答与离线不可用时的明确提示。

## Capabilities and Constraints

### 后端已有模块（严格保持后端 API 与业务契约不变）
1. **认证与个人中心**：`/auth/*`（登录、退出、当前用户资料）。
2. **通知公告**：`/announcements/*`（公开列表/热门/详情）、`/cadre/announcements/*`（干部端列表/新建/编辑/状态上下架/删除/待审核列表/审核/审核历史）。
3. **村务公开 / 公示事项**：`/affairs/*`、`/cadre/affairs/*`。
4. **乡村风采**：`/features/*`、`/cadre/features/*`。
5. **互动交流 / 村民留言**：`/interactions/*`、`/cadre/interactions/*`。
6. **民生服务工单**：`/villager/tickets/*`（提交/我的工单/详情/撤销，支持前端本地草稿）、`/cadre/tickets/*`（查看/受理/办结/关闭）。
7. **人口台账**：`/cadre/population/*`（户号、成员关系、住址、备注）。
8. **房屋土地台账**：`/cadre/house-land/*`（房屋、地块、面积、权利人、权证）。
9. **党建组织信息**：`/cadre/party/*`（党组织名称、类型、书记、党员人数、联系方式）。
10. **媒体资源管理**：`/media/*`（媒体列表与上传，上传依赖真实 OSS 配置）。
11. **管理员用户管理**：`/admin/users/*`（用户列表、详情、创建干部账号、启停状态、删除）。

### AI 板块能力（`SmartVillages-Agent`）
- `GET /health`：服务健康检查。
- `POST /ai/chat`：入参 `{ message: string, session_id?: string }`，返回 `{ answer: string, sources: string[], session_id?: string }`。
- 业务边界：回答必须依据后端实时核验为已发布（`status == 1`）的公告正文；无匹配公告或公告已下架时明确拒答；不编造有效期或审批资格。

### 技术约束
- 前端目录：`SmartVillages-Web/`，技术栈为 Vue 3 (`^3.5.30`) + Vue Router (`^4.5.1`) + Axios (`^1.11.0`) + Vite (`^7.3.1`)。
- 不修改后端 Java 代码与 API 契约；保持现有路由权限守卫（`PUBLIC` / `VILLAGER` / `CADRE` / `ADMIN`）完整有效。
- 前端允许引入额外轻量依赖（如 SVG 图标库、字体等），视觉方向完全放开，不受历史 `.design-context.md` 约束。

## Brand Commitments

- 产品名称：**智慧乡村**（英文/项目名：`SmartVillages`）。
- 根目录历史文件 `.design-context.md` 已确认为过期草稿，不构成视觉风格约束。

## Evidence on Hand

- 后端源码与 11 份模块接口文档：`SmartVillages-Backend/`、`SmartVillages-Backend/docs/api/`。
- 演示流程与真实工程边界：`docs/interview/demo-script.md`、`SmartVillages-Backend/docs/announcement-cache-consistency.md`。
- AI 服务源码：`SmartVillages-Agent/app.py`、`SmartVillages-Agent/tool_calling_demo.py`、`SmartVillages-Agent/sync_announcements.py`。
- **明确缺失项（不得虚构）**：无真实外部客户评价、商业背书或未接口化的量化治理收益；种子 SQL 中的部分示例 OSS 图片地址可能 404，需提供稳健的缺图兜底而非伪造业务数据。

## Product Principles

1. **一屏讲清系统闭环**：公开门户首页直观展现“公开信息 + 民生办事 + 基层治理 + AI 实时核验问答”的完整体系与入口。
2. **双场景各得其所**：公开门户与村民端注重可读性、移动端可用性与低门槛引导；村干部与管理员工作台注重信息清晰度、高效筛选与明确的状态流转。
3. **数据与核验诚实**：所有状态、来源引用、AI 核验结果与服务离线提示均严格忠于真实接口返回，不伪造未接入数据。
4. **全量能力统一收口**：围绕后端 11 个已有模块与 AI 咨询服务重构前端信息架构与页面，补齐缺失前端入口（如 AI 咨询页、公告审核视图），同时零侵入后端接口。

## Accessibility & Inclusion

- 中文排版清晰易读，状态色不单靠颜色传递信息（辅以明确中文标签），桌面端工作台与移动端村民页面均保证舒适的触控与点击目标。
