<script setup>
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { ChevronRight, Users } from "lucide-vue-next";

import { getAdminUserPage } from "@/services/admin.api";
import { getAnnouncementPage } from "@/services/announcement.api";
import { fetchMediaPage } from "@/services/media.api";

const stats = ref({ users: "-", announcements: "-", media: "-" });
const loading = ref(true);

const links = [
  { label: "用户与干部账号管理", desc: "查看系统用户、创建村干部账号及启停账号状态", to: "/admin/users" },
  { label: "公开门户首页", desc: "查看访客与面试官访问的公开门户与 Bento 中枢", to: "/" },
  { label: "AI 公告核验助手", desc: "实时验证向量召回与 Java 后端状态核验问答链路", to: "/assistant" },
];

const modules = ["人口台账", "房屋土地台账", "党建组织信息", "公示事项", "民生工单", "通知公告审核"];

onMounted(async () => {
  try {
    const [users, announcements, media] = await Promise.allSettled([
      getAdminUserPage({ current: 1, size: 1 }),
      getAnnouncementPage({ current: 1, size: 1 }),
      fetchMediaPage({ current: 1, size: 1 }),
    ]);
    stats.value.users = users.status === "fulfilled" ? (users.value.total ?? "-") : "-";
    stats.value.announcements = announcements.status === "fulfilled" ? (announcements.value.total ?? "-") : "-";
    stats.value.media = media.status === "fulfilled" ? (media.value.total ?? "-") : "-";
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="admin-dash">
    <header class="sv-manager-head">
      <div>
        <h2>管理员控制台</h2>
        <p>管理系统用户账号、干部权限与全局内容运行巡检。</p>
      </div>
      <RouterLink to="/admin/users" class="sv-btn sv-btn--primary sv-btn--pill">
        <Users :size="15" />
        <span>管理用户账号</span>
      </RouterLink>
    </header>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <template v-else>
      <section class="kpi-strip">
        <div class="kpi-cell">
          <span>系统用户</span>
          <strong class="sv-tabular">{{ stats.users }}</strong>
          <small>账号与角色权限</small>
        </div>
        <div class="kpi-cell">
          <span>公开公告</span>
          <strong class="sv-tabular">{{ stats.announcements }}</strong>
          <small>当前有效公共通知</small>
        </div>
        <div class="kpi-cell">
          <span>媒体资产</span>
          <strong class="sv-tabular">{{ stats.media }}</strong>
          <small>图片、视频与文档资源</small>
        </div>
      </section>

      <section class="admin-split">
        <div class="sv-card panel-box">
          <div class="panel-head"><h3>常用管理入口</h3></div>
          <div class="dir-list">
            <RouterLink v-for="l in links" :key="l.to" :to="l.to" class="dir-row">
              <div>
                <strong>{{ l.label }}</strong>
                <span>{{ l.desc }}</span>
              </div>
              <ChevronRight :size="15" class="dir-chevron" />
            </RouterLink>
          </div>
        </div>

        <div class="sv-card">
          <h3 style="margin: 0 0 12px; font-size: 15px; font-weight: 680">全栈业务模块覆盖</h3>
          <div class="tag-cloud">
            <span v-for="m in modules" :key="m" class="sv-tag sv-tag--processing">{{ m }}</span>
          </div>
          <p class="sv-muted" style="margin: 14px 0 0; font-size: 13px">
            人口台账、房屋土地、党建组织与公示事项均已在村干部工作台接入完整端到端页面；管理员侧专注账号体系与角色权限控制。
          </p>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.admin-dash { display: grid; gap: 20px; }
.admin-dash .sv-manager-head { margin-bottom: 0; }
.kpi-strip { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); background: var(--surface-card); border: 1px solid var(--border-hairline); border-radius: var(--radius-panel); box-shadow: var(--shadow-sm); overflow: hidden; }
.kpi-cell { padding: 20px 24px; border-right: 1px solid var(--border-hairline); display: grid; gap: 6px; }
.kpi-cell:last-child { border-right: none; }
.kpi-cell span { font-size: 12.5px; font-weight: 600; color: var(--ink-secondary); }
.kpi-cell strong { font-size: 32px; font-weight: 760; letter-spacing: -0.03em; line-height: 1.05; }
.kpi-cell small { font-size: 12px; color: var(--ink-muted); }
.admin-split { display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 18px; align-items: start; }
.panel-box { padding: 0; overflow: hidden; }
.panel-head { padding: 16px 20px; border-bottom: 1px solid var(--border-hairline); }
.panel-head h3 { margin: 0; font-size: 15px; font-weight: 680; }
.dir-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 20px; border-bottom: 1px solid var(--border-hairline); color: var(--ink-primary); }
.dir-row:last-child { border-bottom: none; }
.dir-row:hover { background: var(--surface-hover); color: var(--ink-primary); }
.dir-row strong { display: block; font-size: 13.5px; font-weight: 620; }
.dir-row span { display: block; margin-top: 2px; font-size: 12px; color: var(--ink-secondary); }
.dir-chevron { color: var(--ink-muted); }
.tag-cloud { display: flex; flex-wrap: wrap; gap: 8px; }
@media (max-width: 900px) {
  .kpi-strip, .admin-split { grid-template-columns: 1fr; }
  .kpi-cell { border-right: none; border-bottom: 1px solid var(--border-hairline); }
  .kpi-cell:last-child { border-bottom: none; }
}
</style>
