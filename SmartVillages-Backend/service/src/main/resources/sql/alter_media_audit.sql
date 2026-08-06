-- 媒体资源审核功能迁移
-- 1. 将现有 status=0（禁用）的记录迁移为 status=3（已下架）
UPDATE `media` SET `status` = 3 WHERE `status` = 0;

-- 2. 添加审核字段
ALTER TABLE `media`
  ADD COLUMN `audit_time` DATETIME COMMENT '审核时间',
  ADD COLUMN `audit_user` INT COMMENT '审核人ID';

-- 3. 添加绑定参数字段（延迟绑定：审核通过后才触发绑定）
ALTER TABLE `media`
  ADD COLUMN `bind_target` VARCHAR(20) COMMENT '绑定目标模块：FEATURE/ANNOUNCEMENT/AUTH',
  ADD COLUMN `bind_entity_id` BIGINT COMMENT '绑定实体ID',
  ADD COLUMN `bind_slot` VARCHAR(20) COMMENT '绑定槽位：COVER/VIDEO/IMAGES_APPEND/AVATAR';

-- 4. 修改 status 默认值与注释
ALTER TABLE `media`
  MODIFY COLUMN `status` TINYINT DEFAULT 0 COMMENT '状态：0-待审核 1-已通过 2-已拒绝 3-已下架';

-- 5. 更新表注释
ALTER TABLE `media` COMMENT='媒体资源表（含审核流程，绑定参数用于审核通过后自动绑定）';
