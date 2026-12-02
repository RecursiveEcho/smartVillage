<script setup>
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { ArrowRight, ChevronRight, ClipboardList, Megaphone } from "lucide-vue-next";

import { getCadreAnnouncementPage } from "@/services/announcement.api";
import { fetchCadreServiceTickets } from "@/services/village.api";
import { getCadreInteractionMessagePage } from "@/services/interaction.api";
import { formatDate } from "@/shared/utils/format";

const stats = ref({ announcements: "-", tickets: "-", messages: "-" });
const recentTickets = ref([]);
const loading = ref(true);

const STATUS_MAP = { 0: "待受理", 1: "处理中", 2: "已完成", 3: "已关闭" };
function statusClass(s) {
  if (s === 0) return "sv-tag--pending";
  if (s === 1) return "sv-tag--processing";
  if (s === 2) return "sv-tag--approved";
  return "sv-tag--closed";
}

const directory = [
  { label: "公告发布与审核", desc: "新建、待审审批、审核历史与一键上下架", to: "/cadre/announcements" },
  { label: "民生工单队列", desc: "右侧抽屉审阅详情、受理说明与办结", to: "/cadre/tickets" },
  { label: "人口台账底册", desc: "按户号、成员关系、住址维护常住人口", to: "/cadre/population" },
  { label: "房屋土地台账", desc: "管理地块编号、坐落、面积与权证", to: "/cadre/house-land" },
  { label: "党建组织信息", desc: "维护党组织名称、书记及党员人数", to: "/cadre/party" },
  { label: "公示事项管理", desc: "村务公开事项起草、审批与归档", to: "/cadre/affairs" },
  { label: "村民留言处理", desc: "查看并回复公开互动交流留言", to: "/cadre/interactions" },
  { label: "风采与媒体库", desc: "乡村风采图文发布与附件资源维护", to: "/cadre/features" },
];

onMounted(async () => {
  try {
    const results = await Promise.allSettled([
      getCadreAnnouncementPage({ current: 1, size: 1 }),
      fetchCadreServiceTickets({ current: 1, size: 5 }),
      getCadreInteractionMessagePage({ current: 1, size: 1 }),
    ]);
    stats.value.announcements = results[0].status === "fulfilled" ? (results[0].value.total ?? "-") : "-";
    stats.value.tickets = results[1].status === "fulfilled" ? (results[1].value.total ?? "-") : "-";
    stats.value.messages = results[2].status === "fulfilled" ? (results[2].value.total ?? "-") : "-";
    recentTickets.value = results[1].status === "fulfilled" ? (results[1].value.records ?? []) : [];
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="workbench-overview">
    <header class="sv-manager-head">
      <div>
        <h2>干部工作台</h2>
        <p>集中处理公告审核发布、民生工单办结、留言回复与三大基层治理台账。</p>
      </div>
      <div class="head-actions">
        <RouterLink to="/cadre/announcements" class="sv-btn sv-btn--secondary">
          <Megaphone :size="15" />
          <span>公告审核</span>
        </RouterLink>
        <RouterLink to="/cadre/tickets" class="sv-btn sv-btn--primary sv-btn--pill">
          <ClipboardList :size="15" />
          <span>处理民生工单</span>
        </RouterLink>
      </div>
    </header>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 同步工作台数据...</div>

    <template v-else>
      <!-- Single-Row Hairline KPI Strip -->
      <section class="kpi-strip" aria-label="关键统计">
        <div class="kpi-cell">
          <span>公告总数</span>
          <strong class="sv-tabular">{{ stats.announcements }}</strong>
          <small>含待审核、已通过与已下架</small>
        </div>
        <div class="kpi-cell">
          <span>民生工单</span>
          <strong class="sv-tabular">{{ stats.tickets }}</strong>
          <small>待受理、处理中与已办结</small>
        </div>
        <div class="kpi-cell">
          <span>互动留言</span>
          <strong class="sv-tabular">{{ stats.messages }}</strong>
          <small>公开咨询、建议与回复记录</small>
        </div>
      </section>

      <!-- 2-Column Actionable Workspace Overview -->
      <section class="split-overview">
        <div class="sv-card panel-box">
          <div class="panel-head">
            <h3>最新民生工单动态</h3>
            <RouterLink to="/cadre/tickets" class="panel-link">
              <span>全部工单</span>
              <ArrowRight :size="13" />
            </RouterLink>
          </div>

          <div v-if="recentTickets.length" class="feed-rows">
            <RouterLink
              v-for="t in recentTickets"
              :key="t.id"
              to="/cadre/tickets"
              class="feed-row"
            >
              <div class="feed-main">
                <span class="sv-mono feed-id">#{{ t.id }}</span>
                <strong>{{ t.title }}</strong>
              </div>
              <div class="feed-right">
                <span class="sv-tag" :class="statusClass(t.status)">
                  {{ STATUS_MAP[t.status] ?? t.status }}
                </span>
                <time class="sv-tabular">{{ formatDate(t.createTime) }}</time>
              </div>
            </RouterLink>
          </div>
          <div v-else class="sv-empty">暂无工单记录</div>
        </div>

        <div class="sv-card panel-box">
          <div class="panel-head">
            <h3>治理业务目录</h3>
          </div>
          <div class="dir-list">
            <RouterLink v-for="item in directory" :key="item.to" :to="item.to" class="dir-row">
              <div>
                <strong>{{ item.label }}</strong>
                <span>{{ item.desc }}</span>
              </div>
              <ChevronRight :size="15" class="dir-chevron" />
            </RouterLink>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.workbench-overview {
  display: grid;
  gap: 20px;
}

.workbench-overview .sv-manager-head {
  margin-bottom: 0;
}

.head-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.kpi-strip {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  border-radius: var(--radius-panel);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.kpi-cell {
  padding: 20px 24px;
  border-right: 1px solid var(--border-hairline);
  display: grid;
  gap: 6px;
}

.kpi-cell:last-child {
  border-right: none;
}

.kpi-cell span {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ink-secondary);
}

.kpi-cell strong {
  font-size: 32px;
  font-weight: 760;
  letter-spacing: -0.03em;
  line-height: 1.05;
}

.kpi-cell small {
  font-size: 12px;
  color: var(--ink-muted);
}

.split-overview {
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 18px;
  align-items: start;
}

.panel-box {
  padding: 0;
  overflow: hidden;
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-hairline);
}

.panel-head h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 680;
}

.panel-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12.5px;
  font-weight: 600;
}

.feed-rows,
.dir-list {
  display: flex;
  flex-direction: column;
}

.feed-row,
.dir-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 13px 20px;
  border-bottom: 1px solid var(--border-hairline);
  color: var(--ink-primary);
  transition: background 0.12s ease;
}

.feed-row:last-child,
.dir-row:last-child {
  border-bottom: none;
}

.feed-row:hover,
.dir-row:hover {
  background: var(--surface-hover);
  color: var(--ink-primary);
}

.feed-main {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
  flex: 1;
}

.feed-id {
  font-size: 11.5px;
  color: var(--ink-muted);
}

.feed-main strong {
  font-size: 13.5px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.feed-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.feed-right time {
  font-size: 12px;
  color: var(--ink-muted);
}

.dir-row strong {
  display: block;
  font-size: 13.5px;
  font-weight: 620;
}

.dir-row span {
  display: block;
  margin-top: 2px;
  font-size: 12px;
  color: var(--ink-secondary);
}

.dir-chevron {
  color: var(--ink-muted);
  flex-shrink: 0;
}

@media (max-width: 960px) {
  .kpi-strip,
  .split-overview {
    grid-template-columns: 1fr;
  }

  .kpi-cell {
    border-right: none;
    border-bottom: 1px solid var(--border-hairline);
  }

  .kpi-cell:last-child {
    border-bottom: none;
  }
}
</style>
