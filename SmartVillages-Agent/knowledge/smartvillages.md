 # SmartVillages 项目

SmartVillages 是一个乡村信息管理平台，主要解决公告、媒体和村务信息无法有效传达以及操作无法留痕的问题。

项目使用 Gateway 进行请求转发，Nacos 负责服务发现，Redis 用于缓存和登录限流，JWT 和 Spring Security 用于认证与角色权限控制。

媒体上传后先保存到 OSS 和媒体表，审核通过且绑定信息完整时，通过 RabbitMQ 异步处理媒体绑定。绑定失败的消息进入死信队列，避免无限重试。