<script setup>
import { computed, onMounted, ref } from "vue";
import { CheckCircle2, Clock } from "lucide-vue-next";

import {
  acceptCadreServiceTicket,
  closeCadreServiceTicket,
  completeCadreServiceTicket,
  fetchCadreServiceTicketDetail,
  fetchCadreServiceTickets,
} from "@/services/village.api";
import { showFlash } from "@/shared/ui/flash";
import { formatDate } from "@/shared/utils/format";
import SlideDrawer from "@/shared/ui/SlideDrawer.vue";

const rows = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 10;
const filterStatus = ref("all");

const drawerOpen = ref(false);
const detailLoading = ref(false);
const detailError = ref("");
const detailData = ref(null);
const acceptMode = ref(false);
const handleNote = ref("");
const acceptError = ref("");
const actionLoading = ref(false);

const STATUS_MAP = { 0: "待受理", 1: "处理中", 2: "已完成", 3: "已关闭" };
const statusTabs = [
  { key: "all", label: "全部" },
  { key: "0", label: "待受理" },
  { key: "1", label: "处理中" },
  { key: "2", label: "已完成" },
];

const filteredRows = computed(() => {
  if (filterStatus.value === "all") return rows.value;
  return rows.value.filter((r) => String(r.status) === filterStatus.value);
});

const drawerSteps = computed(() => {
  const s = Number(detailData.value?.status ?? 0);
  if (s === 3) {
    return [
      { label: "村民提交", done: true, active: false },
      { label: "已关闭归档", done: true, active: true },
    ];
  }
  return [
    { label: "待受理", done: s >= 0, active: s === 0 },
    { label: "处理中", done: s >= 1, active: s === 1 },
    { label: "已完成", done: s >= 2, active: s === 2 },
  ];
});

function statusClass(s) {
  if (s === 0) return "sv-tag--pending";
  if (s === 1) return "sv-tag--processing";
  if (s === 2) return "sv-tag--approved";
  return "sv-tag--closed";
}

async function load(page = 1) {
  loading.value = true;
  try {
    const data = await fetchCadreServiceTickets({ current: page, size });
    rows.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

async function openDrawer(r, startAccept = false) {
  drawerOpen.value = true;
  detailLoading.value = true;
  detailError.value = "";
  detailData.value = null;
  acceptMode.value = startAccept;
  handleNote.value = "";
  acceptError.value = "";
  try {
    detailData.value = await fetchCadreServiceTicketDetail(r.id);
  } catch (e) {
    detailError.value = e?.message || "加载工单详情失败";
  } finally {
    detailLoading.value = false;
  }
}

function closeDrawer() {
  drawerOpen.value = false;
  detailData.value = null;
  acceptMode.value = false;
  handleNote.value = "";
  acceptError.value = "";
}

async function submitAccept() {
  acceptError.value = "";
  if (!handleNote.value.trim()) {
    acceptError.value = "请填写受理说明";
    return;
  }
  const id = detailData.value?.id;
  if (!id) return;
  actionLoading.value = true;
  try {
    await acceptCadreServiceTicket(id, { handleNote: handleNote.value.trim() });
    showFlash("工单已受理，状态更新为处理中");
    acceptMode.value = false;
    handleNote.value = "";
    await load(current.value);
    detailData.value = await fetchCadreServiceTicketDetail(id);
  } catch (e) {
    acceptError.value = e?.message || "操作失败";
  } finally {
    actionLoading.value = false;
  }
}

async function submitComplete(id) {
  if (!confirm("确认办结该工单？")) return;
  actionLoading.value = true;
  try {
    await completeCadreServiceTicket(id);
    showFlash("工单已办结");
    await load(current.value);
    if (drawerOpen.value && detailData.value?.id === id) {
      detailData.value = await fetchCadreServiceTicketDetail(id);
    }
  } catch (e) {
    showFlash(e?.message || "办结失败（需由受理人本人操作，且状态为处理中）");
  } finally {
    actionLoading.value = false;
  }
}

async function submitClose(id) {
  if (!confirm("确认关闭该工单？关闭后将标记为已关闭。")) return;
  actionLoading.value = true;
  try {
    await closeCadreServiceTicket(id);
    showFlash("工单已关闭");
    await load(current.value);
    if (drawerOpen.value && detailData.value?.id === id) {
      detailData.value = await fetchCadreServiceTicketDetail(id);
    }
  } catch (e) {
    showFlash(e?.message || "关闭失败（需由受理人本人操作）");
  } finally {
    actionLoading.value = false;
  }
}

onMounted(() => load());
</script>

<template>
  <div>
    <div class="sv-manager-head">
      <div>
        <h2>工单管理</h2>
        <p>点击任意工单行可在右侧抽屉审阅详情、填写受理说明并完成办结。</p>
      </div>
    </div>

    <div class="sv-filter-bar">
      <div class="sv-segmented">
        <button
          v-for="tab in statusTabs"
          :key="tab.key"
          type="button"
          class="sv-segmented-btn"
          :class="{ active: filterStatus === tab.key }"
          @click="filterStatus = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <div v-else class="sv-card sv-table-card">
      <div class="sv-table-wrap">
        <table class="sv-table">
          <thead>
            <tr>
              <th class="col-num">ID</th>
              <th>标题</th>
              <th>类型</th>
              <th>状态</th>
              <th>提交时间</th>
              <th class="col-actions">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in filteredRows" :key="r.id" class="clickable-row" @click="openDrawer(r)">
              <td class="col-num">{{ r.id }}</td>
              <td class="title-cell"><strong>{{ r.title }}</strong></td>
              <td>{{ r.serviceType || "-" }}</td>
              <td>
                <span class="sv-tag" :class="statusClass(r.status)">
                  {{ STATUS_MAP[r.status] ?? r.status }}
                </span>
              </td>
              <td class="sv-tabular">{{ formatDate(r.createTime) }}</td>
              <td class="col-actions" @click.stop>
                <button type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="openDrawer(r)">
                  详情
                </button>
                <button
                  v-if="r.status === 0"
                  type="button"
                  class="sv-btn sv-btn--primary sv-btn--sm"
                  @click="openDrawer(r, true)"
                >
                  受理
                </button>
                <button
                  v-if="r.status === 1"
                  type="button"
                  class="sv-btn sv-btn--primary sv-btn--sm"
                  :disabled="actionLoading"
                  @click="submitComplete(r.id)"
                >
                  办结
                </button>
                <button
                  v-if="r.status === 1"
                  type="button"
                  class="sv-btn sv-btn--ghost sv-btn--sm"
                  :disabled="actionLoading"
                  @click="submitClose(r.id)"
                >
                  关闭
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="!filteredRows.length" class="sv-empty">暂无匹配的工单</div>
    </div>

    <div v-if="pages > 1" class="sv-pager">
      <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
      <span class="sv-pager-current">{{ current }}</span>
      <span class="sv-pager-total">/ {{ pages }}</span>
      <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
    </div>

    <SlideDrawer
      :open="drawerOpen"
      :title="detailData?.title || '工单详情'"
      :subtitle="detailData ? `工单编号 #${detailData.id}` : ''"
      width="560px"
      @close="closeDrawer"
    >
      <div v-if="detailLoading" class="sv-loading-inline"><span class="sv-spinner" /> 加载详情中...</div>
      <p v-else-if="detailError" class="sv-alert">{{ detailError }}</p>
      <div v-else-if="detailData" class="drawer-content">
        <div class="drawer-stepper">
          <div
            v-for="(st, idx) in drawerSteps"
            :key="st.label"
            class="step-chip"
            :class="{ 'is-done': st.done, 'is-active': st.active }"
          >
            <CheckCircle2 v-if="st.done && !st.active" :size="14" />
            <Clock v-else :size="14" />
            <span>{{ idx + 1 }}. {{ st.label }}</span>
          </div>
        </div>

        <div class="detail-grid">
          <div class="detail-item">
            <span>状态</span>
            <strong>
              <span class="sv-tag" :class="statusClass(detailData.status)">
                {{ STATUS_MAP[detailData.status] ?? detailData.status }}
              </span>
            </strong>
          </div>
          <div class="detail-item">
            <span>类型</span>
            <strong>{{ detailData.serviceType || "-" }}</strong>
          </div>
          <div class="detail-item">
            <span>联系电话</span>
            <strong class="sv-tabular">{{ detailData.contactPhone || "-" }}</strong>
          </div>
          <div class="detail-item">
            <span>提交时间</span>
            <strong class="sv-tabular">{{ formatDate(detailData.createTime) || "-" }}</strong>
          </div>
          <div class="detail-item detail-item--full">
            <span>诉求详情</span>
            <p class="detail-text">{{ detailData.detail || "-" }}</p>
          </div>
          <div class="detail-item detail-item--full">
            <span>处理说明</span>
            <p class="detail-text">{{ detailData.handleNote || "暂无受理说明" }}</p>
          </div>
        </div>

        <div v-if="detailData.status === 0 && acceptMode" class="accept-box">
          <div class="sv-form-group" style="margin-bottom: 10px">
            <label class="sv-form-label required">填写受理说明</label>
            <textarea
              v-model="handleNote"
              class="sv-textarea"
              rows="4"
              placeholder="请输入拟安排核查或现场处理说明…"
            ></textarea>
          </div>
          <p v-if="acceptError" class="sv-alert" style="margin-bottom: 10px">{{ acceptError }}</p>
          <div style="display: flex; justify-content: flex-end; gap: 8px">
            <button type="button" class="sv-btn sv-btn--secondary sv-btn--sm" @click="acceptMode = false">取消</button>
            <button type="button" class="sv-btn sv-btn--primary sv-btn--sm" :disabled="actionLoading" @click="submitAccept">
              {{ actionLoading ? "提交中..." : "确认受理" }}
            </button>
          </div>
        </div>
      </div>

      <template #footer>
        <button type="button" class="sv-btn sv-btn--secondary" @click="closeDrawer">关闭</button>
        <button
          v-if="detailData?.status === 0 && !acceptMode"
          type="button"
          class="sv-btn sv-btn--primary"
          @click="acceptMode = true"
        >
          受理该工单
        </button>
        <button
          v-if="detailData?.status === 1"
          type="button"
          class="sv-btn sv-btn--primary"
          :disabled="actionLoading"
          @click="submitComplete(detailData.id)"
        >
          确认办结
        </button>
        <button
          v-if="detailData?.status === 1"
          type="button"
          class="sv-btn sv-btn--danger"
          :disabled="actionLoading"
          @click="submitClose(detailData.id)"
        >
          关闭工单
        </button>
      </template>
    </SlideDrawer>
  </div>
</template>

<style scoped>
.clickable-row {
  cursor: pointer;
}

.title-cell {
  max-width: 280px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.drawer-content {
  display: grid;
  gap: 18px;
}

.drawer-stepper {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}

.step-chip {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 9px 11px;
  border-radius: 9px;
  background: var(--surface-subtle);
  color: var(--ink-muted);
  font-size: 12.5px;
  font-weight: 600;
}

.step-chip.is-done {
  background: var(--status-ok-bg);
  color: var(--status-ok);
}

.step-chip.is-active {
  background: var(--status-info-bg);
  color: var(--status-info);
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.detail-item {
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--surface-subtle);
}

.detail-item--full {
  grid-column: 1 / -1;
}

.detail-item span {
  display: block;
  font-size: 12px;
  color: var(--ink-muted);
  margin-bottom: 4px;
}

.detail-item strong {
  font-size: 13.5px;
}

.detail-text {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.7;
  white-space: pre-wrap;
  color: var(--ink-primary);
}

.accept-box {
  padding: 16px;
  border-radius: 12px;
  border: 1px solid rgba(37, 99, 235, 0.25);
  background: var(--accent-cobalt-soft);
}
</style>
