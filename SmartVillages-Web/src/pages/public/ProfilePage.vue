<script setup>
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { ArrowLeft } from "lucide-vue-next";

import { getCurrentUser } from "@/services/auth.api";
import { currentUser } from "@/shared/auth/session";
import { formatDate } from "@/shared/utils/format";

const loading = ref(true);
const user = ref(null);
const error = ref("");
const avatarBroken = ref(false);

const ROLE_LABEL = { ADMIN: "管理员", CADRE: "村干部", VILLAGER: "村民" };

function roleLabel(r) {
  return ROLE_LABEL[r?.replace(/^ROLE_/i, "").toUpperCase()] ?? r ?? "-";
}

function workbenchPath(r) {
  const normalized = r?.replace(/^ROLE_/i, "").toUpperCase();
  if (normalized === "ADMIN") return "/admin";
  if (normalized === "CADRE") return "/cadre";
  if (normalized === "VILLAGER") return "/village";
  return "/";
}

onMounted(async () => {
  try {
    user.value = await getCurrentUser();
    currentUser.value = user.value;
  } catch {
    error.value = "加载用户信息失败";
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="sv-page-shell profile-shell">
    <header class="sv-page-head">
      <div>
        <h1>账号设置</h1>
        <span>核对当前登录账号的角色权限与基本信息。</span>
      </div>
      <RouterLink
        v-if="user?.role"
        :to="workbenchPath(user.role)"
        class="sv-btn sv-btn--secondary sv-btn--sm"
      >
        <ArrowLeft :size="14" />
        <span>返回所属工作台</span>
      </RouterLink>
    </header>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>
    <div v-else-if="error" class="sv-alert">{{ error }}</div>

    <section v-else class="settings-panel">
      <div class="settings-top">
        <div class="avatar">
          <img
            v-if="user?.avatar && !avatarBroken"
            :src="user.avatar"
            alt="头像"
            @error="avatarBroken = true"
          />
          <span v-else>{{ (user?.username || "U")[0].toUpperCase() }}</span>
        </div>
        <div>
          <h2>{{ user?.username }}</h2>
          <span
            class="sv-tag"
            :class="
              roleLabel(user?.role) === '管理员'
                ? 'sv-tag--approved'
                : roleLabel(user?.role) === '村干部'
                  ? 'sv-tag--processing'
                  : 'sv-tag--draft'
            "
          >
            {{ roleLabel(user?.role) }}
          </span>
        </div>
      </div>

      <div class="settings-rows">
        <div class="setting-row">
          <span>用户 ID</span>
          <strong class="sv-mono">{{ user?.id }}</strong>
        </div>
        <div class="setting-row">
          <span>用户名</span>
          <strong>{{ user?.username }}</strong>
        </div>
        <div class="setting-row">
          <span>所属角色</span>
          <strong>{{ roleLabel(user?.role) }}</strong>
        </div>
        <div v-if="user?.phone" class="setting-row">
          <span>手机号</span>
          <strong class="sv-tabular">{{ user.phone }}</strong>
        </div>
        <div v-if="user?.createTime" class="setting-row">
          <span>注册时间</span>
          <strong class="sv-tabular">{{ formatDate(user.createTime) }}</strong>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.profile-shell {
  max-width: 660px;
}

.settings-panel {
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-bento);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.settings-top {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
  border-bottom: 1px solid var(--border-hairline);
  background: var(--surface-subtle);
}

.avatar {
  width: 56px;
  height: 56px;
  border-radius: 16px;
  overflow: hidden;
  background: var(--surface-obsidian);
  color: #ffffff;
  font-size: 20px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.settings-top h2 {
  margin: 0 0 6px;
  font-size: 18px;
  font-weight: 720;
}

.settings-rows {
  padding: 6px 24px;
}

.setting-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 0;
  border-bottom: 1px solid var(--border-hairline);
}

.setting-row:last-child {
  border-bottom: none;
}

.setting-row span {
  font-size: 13.5px;
  color: var(--ink-secondary);
}

.setting-row strong {
  font-size: 14px;
  font-weight: 620;
  color: var(--ink-primary);
}
</style>
