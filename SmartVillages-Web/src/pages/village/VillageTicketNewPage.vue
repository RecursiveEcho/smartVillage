<script setup>
import { onMounted, reactive, ref, watch } from "vue";
import { useRouter } from "vue-router";
import { FileEdit, Save, Send, Trash2 } from "lucide-vue-next";

import { createServiceTicket } from "@/services/village.api";
import {
  clearWip,
  deleteDraftEntry,
  readDraftList,
  readWip,
  saveDraftEntry,
  writeWip,
} from "@/shared/drafts/ticketDraftStorage";
import { showFlash } from "@/shared/ui/flash";
import { formatDate } from "@/shared/utils/format";

const router = useRouter();
const form = reactive({
  serviceType: "other",
  title: "",
  detail: "",
  contactPhone: "",
});
const saving = ref(false);
const error = ref("");
const activeDraftId = ref(null);
const restoredFromWip = ref(false);
const savedDrafts = ref([]);

const SERVICE_TYPES = [
  { value: "subsidy", label: "补贴申请" },
  { value: "employment", label: "就业服务" },
  { value: "medical", label: "医疗救助" },
  { value: "dispute", label: "矛盾调解" },
  { value: "other", label: "其他" },
];

function refreshDrafts() {
  savedDrafts.value = readDraftList();
}

onMounted(() => {
  const wip = readWip();
  if (wip && (wip.title || wip.detail || wip.contactPhone)) {
    form.serviceType = wip.serviceType || "other";
    form.title = wip.title || "";
    form.detail = wip.detail || "";
    form.contactPhone = wip.contactPhone || "";
    restoredFromWip.value = true;
  }
  refreshDrafts();
});

watch(
  () => ({ ...form }),
  (val) => {
    writeWip(val);
  },
  { deep: true },
);

function saveAsDraft() {
  if (!form.title.trim() && !form.detail.trim()) {
    error.value = "请至少填写标题或内容后再存草稿";
    return;
  }
  error.value = "";
  activeDraftId.value = saveDraftEntry({
    id: activeDraftId.value,
    serviceType: form.serviceType,
    title: form.title,
    detail: form.detail,
    contactPhone: form.contactPhone,
  });
  refreshDrafts();
  showFlash("已保存至本地草稿箱");
}

function loadDraft(draft) {
  form.serviceType = draft.serviceType || "other";
  form.title = draft.title || "";
  form.detail = draft.detail || "";
  form.contactPhone = draft.contactPhone || "";
  activeDraftId.value = draft.id;
  restoredFromWip.value = false;
  showFlash("已载入草稿内容");
}

function removeDraft(id) {
  deleteDraftEntry(id);
  if (activeDraftId.value === id) {
    activeDraftId.value = null;
  }
  refreshDrafts();
}

function discardWip() {
  form.serviceType = "other";
  form.title = "";
  form.detail = "";
  form.contactPhone = "";
  activeDraftId.value = null;
  restoredFromWip.value = false;
  clearWip();
}

async function submit() {
  error.value = "";
  if (!form.serviceType) {
    error.value = "请选择服务类型";
    return;
  }
  if (!form.title.trim()) {
    error.value = "请输入工单标题";
    return;
  }
  if (!form.detail.trim()) {
    error.value = "请输入工单内容";
    return;
  }
  saving.value = true;
  try {
    const id = await createServiceTicket({
      serviceType: form.serviceType,
      title: form.title.trim(),
      detail: form.detail.trim(),
      contactPhone: form.contactPhone.trim() || undefined,
    });
    clearWip();
    if (activeDraftId.value) {
      deleteDraftEntry(activeDraftId.value);
    }
    router.replace(`/village/tickets/${id}`);
  } catch (e) {
    error.value = e?.message || "提交失败";
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <div>
    <div class="sv-manager-head">
      <div>
        <h2>提交民生工单</h2>
        <p>描述您的具体诉求，提交后将进入村干部受理与办结闭环；编辑内容会自动暂存本地草稿。</p>
      </div>
    </div>

    <div v-if="restoredFromWip" class="draft-banner">
      <div class="draft-banner-copy">
        <FileEdit :size="15" />
        <span>已自动恢复上次未提交的本地工单草稿</span>
      </div>
      <button type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="discardWip">
        清空重写
      </button>
    </div>

    <div class="ticket-layout">
      <section class="sv-card ticket-form-card">
        <div class="sv-form-group">
          <label class="sv-form-label required">服务类型</label>
          <div class="sv-segmented" style="flex-wrap: wrap">
            <button
              v-for="item in SERVICE_TYPES"
              :key="item.value"
              type="button"
              class="sv-segmented-btn"
              :class="{ active: form.serviceType === item.value }"
              @click="form.serviceType = item.value"
            >
              {{ item.label }}
            </button>
          </div>
        </div>

        <div class="sv-form-group">
          <label class="sv-form-label required">工单标题</label>
          <input v-model="form.title" class="sv-input" placeholder="例如：东组村道夜间路灯故障报修" />
        </div>

        <div class="sv-form-group">
          <label class="sv-form-label required">详细描述</label>
          <textarea
            v-model="form.detail"
            class="sv-textarea"
            rows="6"
            placeholder="请写清楚具体地点、问题情况及希望协调处理的事项…"
          ></textarea>
        </div>

        <div class="sv-form-group">
          <label class="sv-form-label">联系电话</label>
          <input v-model="form.contactPhone" class="sv-input" placeholder="选填，方便村干部回访核对" />
        </div>

        <p v-if="error" class="sv-alert" style="margin-bottom: 14px">{{ error }}</p>

        <div class="form-actions">
          <button type="button" class="sv-btn sv-btn--secondary" @click="router.back()">取消</button>
          <button type="button" class="sv-btn sv-btn--secondary" @click="saveAsDraft">
            <Save :size="14" />
            <span>存为草稿</span>
          </button>
          <button type="button" class="sv-btn sv-btn--primary sv-btn--pill" :disabled="saving" @click="submit">
            <Send :size="14" />
            <span>{{ saving ? "提交中..." : "正式提交工单" }}</span>
          </button>
        </div>
      </section>

      <aside class="sv-card draft-aside">
        <h3>本地草稿箱（{{ savedDrafts.length }}）</h3>
        <div v-if="savedDrafts.length" class="draft-list">
          <div v-for="d in savedDrafts" :key="d.id" class="draft-item">
            <button type="button" class="draft-load" @click="loadDraft(d)">
              <strong>{{ d.title || "未命名草稿" }}</strong>
              <time class="sv-tabular">{{ formatDate(d.savedAt) }}</time>
            </button>
            <button type="button" class="draft-del" title="删除草稿" @click="removeDraft(d.id)">
              <Trash2 :size="14" />
            </button>
          </div>
        </div>
        <p v-else class="draft-empty">暂无保存的草稿，正在输入的内容会自动缓存在当前浏览器中。</p>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.draft-banner {
  margin-bottom: 16px;
  padding: 10px 14px;
  background: var(--accent-cobalt-soft);
  border: 1px solid rgba(37, 99, 235, 0.2);
  border-radius: var(--radius-control);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
}

.draft-banner-copy {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 600;
  color: var(--accent-cobalt);
}

.ticket-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 280px;
  gap: 18px;
  align-items: start;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  flex-wrap: wrap;
  gap: 10px;
  padding-top: 6px;
}

.draft-aside h3 {
  margin: 0 0 12px;
  font-size: 14.5px;
  font-weight: 680;
}

.draft-list {
  display: grid;
  gap: 8px;
}

.draft-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 11px;
  border: 1px solid var(--border-hairline);
  border-radius: 10px;
  background: var(--surface-subtle);
}

.draft-load {
  flex: 1;
  min-width: 0;
  border: none;
  background: transparent;
  padding: 0;
  text-align: left;
  display: grid;
  gap: 2px;
}

.draft-load strong {
  font-size: 13px;
  color: var(--ink-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.draft-load:hover strong {
  color: var(--accent-cobalt);
}

.draft-load time {
  font-size: 11px;
  color: var(--ink-muted);
}

.draft-del {
  border: none;
  background: transparent;
  color: var(--ink-muted);
  padding: 4px;
  display: inline-flex;
}

.draft-del:hover {
  color: var(--status-danger);
}

.draft-empty {
  margin: 0;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--ink-muted);
}

@media (max-width: 900px) {
  .ticket-layout {
    grid-template-columns: 1fr;
  }
}
</style>
