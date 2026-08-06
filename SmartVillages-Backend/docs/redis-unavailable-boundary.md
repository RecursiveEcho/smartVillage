# Redis 不可用边界记录

## 当前行为

`RedisJsonCacheTool#getObject(key, type, loader)` 在首次读取 Redis 时，如果 Redis 连接失败，异常会继续向上抛出，当前请求失败。此时不会执行 `loader.get()` 查询数据库，也不会尝试获取分布式锁。

## 测试证据

测试方法 `getObject_whenRedisReadFails_propagatesExceptionWithoutFallback()` 通过，验证了：

- `RedisConnectionFailureException` 会向外抛出；
- `loader.get()` 不会执行；
- 分布式锁不会被调用。

完整测试类验证命令：

```bash
mvn -pl common test -Dtest=RedisJsonCacheToolTest
```

验证结果：14 个测试全部通过，0 失败，0 错误。

## 当前未实现

当前没有实现 Redis 不可用时的受控数据库降级，也没有实现降级并发数量限制和统一的“服务繁忙”响应。现有测试只证明当前失败边界，不证明系统已具备降级或 MySQL 保护能力。

## 后续可选方案

在确认 MySQL 可承受的额外负载后，可以对降级查库设置并发上限：只允许少量请求执行 `loader.get()`，其余请求快速失败并返回受控的服务繁忙响应，避免 Redis 故障进一步压垮 MySQL。
