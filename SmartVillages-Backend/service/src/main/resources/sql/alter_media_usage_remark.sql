-- 已有库执行一次：媒体用途说明（对应门户哪个位置、第几张图等）
ALTER TABLE `media`
  ADD COLUMN `usage_remark` VARCHAR(200) NULL COMMENT '用途说明：用于哪个模块/位置' AFTER `category`;
