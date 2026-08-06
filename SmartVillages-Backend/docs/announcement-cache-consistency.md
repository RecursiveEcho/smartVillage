# 公告缓存一致性修复记录

## 原问题

`updateAnnouncement()` 和 `updateStatus()` 位于事务中。虽然代码顺序是先更新数据库、再删除缓存，但数据库事务是在方法正常返回后才真正提交。

如果在事务提交前删除详情缓存或增加列表缓存版本，并发请求可能在缓存未命中后读取数据库中的旧数据，并把旧数据写入缓存。随后原事务提交，数据库已经更新，但缓存中仍可能保留旧数据。

## 修复方式

使用 `TransactionSynchronizationManager` 注册事务同步回调，将缓存失效操作放入 `afterCommit()`：

- 删除公告详情缓存；
- 增加公告列表缓存版本，使旧版本的分页缓存不再被读取。

只有数据库事务提交成功后，Spring 才会调用 `afterCommit()`。事务回滚时不会执行这两个缓存操作，避免删除仍然有效的旧缓存。

`updateAnnouncement()` 和 `updateStatus()` 复用同一个提交后缓存失效方法，避免两个写入口继续保留相同的提交前旧数据回填窗口。

## 测试结果

`AnnouncementServiceImplTest` 覆盖以下边界：

1. 回调注册后、事务提交前不操作 Redis；
2. 事务提交成功后删除详情缓存并增加列表缓存版本；
3. 事务回滚后不操作 Redis。

最终测试结果：

```text
Tests run: 3, Failures: 0, Errors: 0
BUILD SUCCESS
```

验证命令：

```bash
mvn -pl announcement clean test -Dtest=AnnouncementServiceImplTest
```

## 排障记录

首次运行三个测试时出现 `NoClassDefFoundError: RedisDistributedLock`。检查编译产物后发现，IDE 曾生成包含未解析类型描述符的旧 `AnnouncementServiceImpl.class`。Maven 因增量编译判断源码无需重新编译，继续复用了该错误产物。

清理 `announcement/target` 并使用 Maven 重新编译后，三个测试全部通过。该问题属于旧编译产物污染，不是新增测试的业务逻辑错误。
