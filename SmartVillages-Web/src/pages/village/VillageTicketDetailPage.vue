<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink, useRoute } from "vue-router";
import { ArrowLeft, CheckCircle2, Clock } from "lucide-vue-next";

import { fetchMyServiceTicketDetail, closeMyServiceTicket } from "@/services/village.api";
import { formatDate } from "@/shared/utils/format";

const route = useRoute();
const id = route.params.id;

const detail = ref(null);
const loading = ref(true);
const error = ref("");

const STATUS_MAP = { 0: "待受理", 1: "处理中", 2: "已完成", 3: "已关闭" };
function statusClass(s) {
  if (s === 0) return "sv-tag--pending";
  if (s === 1) return "sv-tag--processing";
  if (s === 2) return "sv-tag--approved";
  return "sv-tag--closed";
}

const steps = computed(() => {
  const s = Number(detail.value?.status ?? 0);
  if (s === 3) {
    return [
      { label: "已提交工单", done: true, active: false },
      { label: "已关闭归档", done: true, active: true },
    ];
  }
  return [
    { label: "村民提交", done: s >= 0, active: s === 0 },
    { label: "干部受理中", done: s >= 1, active: s === 1 },
    { label: "已办结反馈", done: s >= 2, active: s === 2 },
  ];
});

onMounted(async () => {
  try {
    detail.value = await fetchMyServiceTicketDetail(id);
  } catch {
    error.value = "加载工单详情失败";
  } finally {
    loading.value = false;
  }
});

async function handleClose() {
  if (!confirm("确认关闭该工单？")) return;
  try {
    await closeMyServiceTicket(id);
    detail.value.status = 3;
  } catch {
    alert("操作失败");
  }
}
</script>

<template>
  <div class="detail-wrap">
    <RouterLink to="/village/tickets" class="sv-back-link">
      <ArrowLeft :size="15" />
      <span>返回我的工单</span>
    </RouterLink>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>
    <div v-else-if="error" class="sv-alert">{{ error }}</div>

    <article v-else class="sv-article-card ticket-detail">
      <div class="detail-head">
        <h1>{{ detail.title }}</h1>
        <span class="sv-tag" :class="statusClass(detail.status)">
          {{ STATUS_MAP[detail.status] ?? detail.status }}
        </span>
      </div>

      <div class="progress-bar">
        <div
          v-for="(step, idx) in steps"
          :key="step.label"
          class="progress-step"
          :class="{ 'is-done': step.done, 'is-active': step.active }"
        >
          <CheckCircle2 v-if="step.done && !step.active" :size="15" />
          <Clock v-else :size="15" />
          <span>{{ idx + 1 }}. {{ step.label }}</span>
        </div>
      </div>

      <div class="meta-grid">
        <div>
          <span>提交时间</span>
          <strong class="sv-tabular">{{ formatDate(detail.createTime) }}</strong>
        </div>
        <div v-if="detail.serviceType">
          <span>服务类型</span>
          <strong>{{ detail.serviceType }}</strong>
        </div>
        <div v-if="detail.contactPhone">
          <span>联系电话</span>
          <strong class="sv-tabular">{{ detail.contactPhone }}</strong>
        </div>
      </div>

      <div class="detail-body">{{ detail.detail || detail.content || "暂无描述" }}</div>

      <div v-if="detail.handleNote" class="cadre-note">
        <strong>村干部受理说明</strong>
        <p>{{ detail.handleNote }}</p>
      </div>

      <div v-if="detail.status === 0" class="detail-actions">
        <button type="button" class="sv-btn sv-btn--danger" @click="handleClose">撤销 / 关闭工单</button>
      </div>
    </article>
  </div>
</template>

<style scoped>
.detail-wrap {
  max-width: 780px;
}

.ticket-detail {
  max-width: none;
}

.detail-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.detail-head h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 740;
  letter-spacing: -0.025em;
}

.progress-bar {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 20px;
}

.progress-step {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--surface-subtle);
  color: var(--ink-muted);
  font-size: 13px;
  font-weight: 600;
}

.progress-step.is-done {
  background: var(--status-ok-bg);
  color: var(--status-ok);
}

.progress-step.is-active {
  background: var(--status-info-bg);
  color: var(--status-info);
}

.meta-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
  padding: 14px 16px;
  border-radius: 10px;
  background: var(--surface-subtle);
  margin-bottom: 18px;
}

.meta-grid span {
  display: block;
  font-size: 12px;
  color: var(--ink-muted);
}

.meta-grid strong {
  display: block;
  margin-top: 2px;
  font-size: 13.5px;
}

.detail-body {
  font-size: 15px;
  line-height: 1.8;
  white-space: pre-wrap;
  margin-bottom: 20px;
}

.cadre-note {
  padding: 14px 16px;
  border-radius: 10px;
  background: var(--status-ok-bg);
  margin-bottom: 18px;
}

.cadre-note strong {
  display: block;
  font-size: 13px;
  color: var(--status-ok);
  margin-bottom: 4px;
}

.cadre-note p {
  margin: 0;
  font-size: 14px;
  line-height: 1.7;
  white-space: pre-wrap;
}

.detail-actions {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 640px) {
  .progress-bar {
    grid-template-columns: 1fr;
  }
}
</style>
