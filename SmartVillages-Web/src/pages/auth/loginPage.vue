<script setup>
import { reactive, ref } from "vue";
import { RouterLink, useRoute, useRouter } from "vue-router";
import { ArrowLeft, KeyRound, ShieldCheck } from "lucide-vue-next";

import { login } from "@/services/auth.api";
import { setToken } from "@/shared/auth/token";
import { currentUser, ensureUser, invalidateUserCache } from "@/shared/auth/session";

const route = useRoute();
const router = useRouter();

const form = reactive({ username: "", password: "" });
const loading = ref(false);
const error = ref("");
const activeDemo = ref("");

const demoAccounts = [
  { key: "villager", role: "村民端", username: "villager_zhang", desc: "浏览公告 · 提交民生工单 · 留言" },
  { key: "cadre", role: "干部端", username: "cadre_wang", desc: "审核公告 · 受理办结工单 · 管理台账" },
  { key: "admin", role: "管理员", username: "admin", desc: "用户启停控制 · 创建村干部账号" },
];

function fillDemo(item) {
  activeDemo.value = item.key;
  form.username = item.username;
  form.password = "123456";
  error.value = "";
}

async function handleLogin() {
  error.value = "";
  if (!form.username.trim() || !form.password) {
    error.value = "请输入用户名和密码";
    return;
  }

  loading.value = true;
  try {
    const result = await login({ username: form.username, password: form.password });
    setToken(result.token);
    invalidateUserCache();
    await ensureUser();

    const redirect = route.query.redirect || getDefaultRoute();
    router.replace(redirect);
  } catch (e) {
    error.value = e?.message || "登录失败，请检查用户名和密码";
  } finally {
    loading.value = false;
  }
}

function getDefaultRoute() {
  const role = currentUser.value?.role?.replace(/^ROLE_/i, "").toUpperCase();
  if (role === "ADMIN") return "/admin";
  if (role === "CADRE") return "/cadre";
  if (role === "VILLAGER") return "/village";
  return "/";
}
</script>

<template>
  <div class="auth-canvas">
    <div class="auth-topbar">
      <RouterLink to="/" class="auth-back">
        <ArrowLeft :size="15" />
        <span>返回智慧乡村门户</span>
      </RouterLink>
    </div>

    <main class="auth-center">
      <div class="auth-card">
        <div class="auth-head">
          <div class="auth-mark">
            <ShieldCheck :size="20" :stroke-width="2" />
          </div>
          <h1>登录智慧乡村</h1>
          <p>按账号角色自动进入村民中心、干部工作台或管理员后台。</p>
        </div>

        <div class="demo-switcher" aria-label="演示账号快捷填入">
          <div class="demo-label">演示账号一键填入（密码 <code class="sv-mono">123456</code>）</div>
          <div class="demo-tabs">
            <button
              v-for="item in demoAccounts"
              :key="item.key"
              type="button"
              class="demo-btn"
              :class="{ active: activeDemo === item.key }"
              @click="fillDemo(item)"
            >
              <strong>{{ item.role }}</strong>
              <span class="sv-mono">{{ item.username }}</span>
            </button>
          </div>
          <p v-if="activeDemo" class="demo-hint">
            {{ demoAccounts.find((d) => d.key === activeDemo)?.desc }}
          </p>
        </div>

        <form class="auth-form" @submit.prevent="handleLogin">
          <div class="sv-form-group">
            <label class="sv-form-label" for="sv-login-user">用户名</label>
            <input
              id="sv-login-user"
              v-model.trim="form.username"
              type="text"
              class="sv-input"
              placeholder="villager_zhang / cadre_wang / admin"
              autocomplete="username"
            />
          </div>

          <div class="sv-form-group">
            <label class="sv-form-label" for="sv-login-pass">密码</label>
            <input
              id="sv-login-pass"
              v-model="form.password"
              type="password"
              class="sv-input"
              placeholder="请输入密码"
              autocomplete="current-password"
            />
          </div>

          <p v-if="error" class="sv-alert" style="margin: 0 0 14px">{{ error }}</p>

          <button type="submit" class="sv-btn sv-btn--primary auth-submit" :disabled="loading">
            <KeyRound :size="15" />
            <span>{{ loading ? "验证身份中..." : "登录并进入工作台" }}</span>
          </button>
        </form>
      </div>
    </main>
  </div>
</template>

<style scoped>
.auth-canvas {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--surface-canvas);
  background-image: radial-gradient(rgba(15, 23, 42, 0.08) 1px, transparent 1px);
  background-size: 24px 24px;
}

.auth-topbar {
  width: min(1140px, calc(100% - 32px));
  margin: 0 auto;
  padding: 20px 0;
}

.auth-back {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 13px;
  border-radius: var(--radius-pill);
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  color: var(--ink-secondary);
  font-size: 13px;
  font-weight: 580;
  box-shadow: var(--shadow-sm);
}

.auth-back:hover {
  color: var(--ink-primary);
  border-color: var(--border-strong);
}

.auth-center {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 12px 16px 48px;
}

.auth-card {
  width: min(100%, 440px);
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-bento);
  padding: 32px;
  box-shadow: var(--shadow-lg);
}

.auth-head {
  text-align: center;
  margin-bottom: 24px;
}

.auth-mark {
  width: 44px;
  height: 44px;
  margin: 0 auto 14px;
  border-radius: 12px;
  background: var(--surface-obsidian);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.auth-head h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 760;
  letter-spacing: -0.025em;
}

.auth-head p {
  margin: 8px 0 0;
  font-size: 13.5px;
  color: var(--ink-secondary);
}

.demo-switcher {
  padding: 14px;
  border-radius: 12px;
  background: var(--surface-subtle);
  border: 1px solid var(--border-hairline);
  margin-bottom: 22px;
}

.demo-label {
  font-size: 12px;
  color: var(--ink-secondary);
  margin-bottom: 10px;
}

.demo-tabs {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 6px;
}

.demo-btn {
  padding: 8px 6px;
  border-radius: 9px;
  border: 1px solid var(--border-hairline);
  background: var(--surface-card);
  color: var(--ink-primary);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  transition: border-color 0.14s ease, box-shadow 0.14s ease;
}

.demo-btn strong {
  font-size: 12.5px;
}

.demo-btn span {
  font-size: 10.5px;
  color: var(--ink-muted);
}

.demo-btn.active {
  border-color: var(--accent-cobalt);
  box-shadow: 0 0 0 2px var(--accent-cobalt-soft);
}

.demo-hint {
  margin: 10px 0 0;
  font-size: 12px;
  color: var(--accent-cobalt);
  text-align: center;
}

.auth-submit {
  width: 100%;
  min-height: 42px;
  border-radius: var(--radius-control);
}

@media (max-width: 480px) {
  .auth-card {
    padding: 24px 20px;
  }

  .demo-tabs {
    grid-template-columns: 1fr;
  }
}
</style>
