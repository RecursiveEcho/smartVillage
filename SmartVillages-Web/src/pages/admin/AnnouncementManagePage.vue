<script setup>
import { computed, onMounted, ref } from "vue";
import { Plus } from "lucide-vue-next";

import {
  auditCadreAnnouncement,
  createCadreAnnouncement,
  deleteCadreAnnouncement,
  getAuditedCadreAnnouncementPage,
  getCadreAnnouncementPage,
  getPendingCadreAnnouncementPage,
  updateCadreAnnouncement,
  updateCadreAnnouncementStatus,
} from "@/services/announcement.api";
import { showFlash } from "@/shared/ui/flash";
import { formatDate } from "@/shared/utils/format";
import SlideDrawer from "@/shared/ui/SlideDrawer.vue";

const activeTab = ref("all");
const rows = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 10;

const showForm = ref(false);
const editId = ref(null);
const saving = ref(false);
const emptyForm = () => ({ title: "", content: "", type: 1, isTop: 0 });
const form = ref(emptyForm());
const formError = ref("");

const typeMap = { 1: "村务", 2: "政策", 3: "民生", 4: "应急" };
const statusMap = { 0: "待审核", 1: "已通过", 2: "已拒绝", 3: "已下架" };

function normalizeIsTop(value) {
  return Number(value) === 1 ? 1 : 0;
}

function statusClass(s) {
  if (s === 0) return "sv-tag--pending";
  if (s === 1) return "sv-tag--approved";
  if (s === 2) return "sv-tag--rejected";
  return "sv-tag--closed";
}

const timeColumnLabel = computed(() =>
  activeTab.value === "audited" ? "审核/发布时间" : "发布/创建时间",
);

function switchTab(tabKey) {
  activeTab.value = tabKey;
  current.value = 1;
  load(1);
}

async function load(page = 1) {
  loading.value = true;
  try {
    const params = { current: page, size };
    let data;
    if (activeTab.value === "pending") {
      data = await getPendingCadreAnnouncementPage(params);
    } else if (activeTab.value === "audited") {
      data = await getAuditedCadreAnnouncementPage(params);
    } else {
      data = await getCadreAnnouncementPage(params);
    }
    rows.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editId.value = null;
  form.value = emptyForm();
  formError.value = "";
  showForm.value = true;
}

function openEdit(r) {
  editId.value = r.id;
  form.value = {
    title: r.title,
    content: r.content,
    type: r.type,
    isTop: normalizeIsTop(r.isTop),
  };
  formError.value = "";
  showForm.value = true;
}

function closeForm() {
  showForm.value = false;
  editId.value = null;
}

async function submitForm() {
  formError.value = "";
  if (!form.value.title.trim()) {
    formError.value = "请输入标题";
    return;
  }
  if (!form.value.content.trim()) {
    formError.value = "请输入内容";
    return;
  }
  saving.value = true;
  try {
    const payload = {
      title: form.value.title.trim(),
      content: form.value.content.trim(),
      type: Number(form.value.type),
      isTop: normalizeIsTop(form.value.isTop),
    };
    if (editId.value) {
      await updateCadreAnnouncement(editId.value, payload);
      showFlash("公告已更新");
    } else {
      await createCadreAnnouncement(payload);
      showFlash("公告已提交审核");
    }
    closeForm();
    await load(current.value);
  } catch (e) {
    formError.value = e?.message || "保存失败";
  } finally {
    saving.value = false;
  }
}

async function toggleStatus(r) {
  const nextStatus = Number(r.status) === 1 ? 3 : 1;
  const label = nextStatus === 3 ? "下架" : "重新发布";
  if (!confirm(`确认${label}公告「${r.title}」？`)) return;
  try {
    await updateCadreAnnouncementStatus(r.id, nextStatus);
    showFlash(`公告已${label}`);
    await load(current.value);
  } catch (e) {
    showFlash(e?.message || `${label}失败`);
  }
}

async function handleAudit(r, status) {
  const label = status === 1 ? "审核通过" : "审核拒绝";
  if (!confirm(`确认${label}公告「${r.title}」？`)) return;
  try {
    await auditCadreAnnouncement(r.id, status);
    showFlash(`已${label}`);
    await load(current.value);
  } catch (e) {
    showFlash(e?.message || "审核操作失败");
  }
}

async function remove(r) {
  if (!confirm(`确认删除公告「${r.title}」？`)) return;
  try {
    await deleteCadreAnnouncement(r.id);
    showFlash("公告已删除");
    load(current.value);
  } catch (e) {
    showFlash(e?.message || "删除失败");
  }
}

onMounted(() => load());
</script>

<template>
  <div class="announce-manage">
    <div class="sv-manager-head">
      <div>
        <h2>公告管理</h2>
        <p>支持新建发布、编辑、上下架与待审核公告审批；AI 问答仅引用当前“已通过”的有效公告。</p>
      </div>
      <button type="button" class="sv-btn sv-btn--primary sv-btn--pill" @click="openCreate">
        <Plus :size="15" />
        <span>发布公告</span>
      </button>
    </div>

    <div class="sv-filter-bar">
      <div class="sv-segmented" role="tablist" aria-label="公告视图切换">
        <button type="button" role="tab" class="sv-segmented-btn" :class="{ active: activeTab === 'all' }" @click="switchTab('all')">
          全部公告
        </button>
        <button type="button" role="tab" class="sv-segmented-btn" :class="{ active: activeTab === 'pending' }" @click="switchTab('pending')">
          待审核
        </button>
        <button type="button" role="tab" class="sv-segmented-btn" :class="{ active: activeTab === 'audited' }" @click="switchTab('audited')">
          审核历史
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
              <th>类型</th>
              <th>标题</th>
              <th>置顶</th>
              <th>状态</th>
              <th>{{ timeColumnLabel }}</th>
              <th class="col-actions">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in rows" :key="r.id">
              <td class="col-num">{{ r.id }}</td>
              <td><span class="sv-tag sv-tag--draft">{{ typeMap[r.type] ?? "公告" }}</span></td>
              <td class="title-cell" :title="r.title"><strong>{{ r.title }}</strong></td>
              <td>
                <span v-if="normalizeIsTop(r.isTop)" class="sv-tag sv-tag--disabled">置顶</span>
                <span v-else class="sv-tag sv-tag--draft">否</span>
              </td>
              <td>
                <span class="sv-tag" :class="statusClass(r.status)">
                  {{ statusMap[r.status] ?? r.status }}
                </span>
              </td>
              <td class="sv-tabular">{{ formatDate(r.auditTime || r.publishTime || r.createTime) }}</td>
              <td class="col-actions">
                <template v-if="activeTab === 'pending'">
                  <button type="button" class="sv-btn sv-btn--primary sv-btn--sm" @click="handleAudit(r, 1)">通过</button>
                  <button type="button" class="sv-btn sv-btn--danger sv-btn--sm" @click="handleAudit(r, 2)">拒绝</button>
                </template>
                <template v-else>
                  <button v-if="Number(r.status) === 1" type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="toggleStatus(r)">下架</button>
                  <button v-else-if="Number(r.status) === 3" type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="toggleStatus(r)">重新发布</button>
                  <button v-if="r.status !== 1 && activeTab === 'all'" type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="openEdit(r)">编辑</button>
                  <button v-if="activeTab === 'all'" type="button" class="sv-btn sv-btn--ghost sv-btn--sm danger-btn" @click="remove(r)">删除</button>
                </template>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="!rows.length" class="sv-empty">
        {{ activeTab === "pending" ? "暂无待审核公告" : activeTab === "audited" ? "暂无审核历史记录" : "暂无公告" }}
      </div>
    </div>

    <div v-if="pages > 1" class="sv-pager">
      <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
      <span class="sv-pager-current">{{ current }}</span>
      <span class="sv-pager-total">/ {{ pages }}</span>
      <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
    </div>

    <SlideDrawer
      :open="showForm"
      :title="editId ? '编辑公告' : '发布新公告'"
      subtitle="提交后进入审核流程，通过审核即对公开门户与 AI 核验生效"
      width="560px"
      @close="closeForm"
    >
      <div class="sv-form-group">
        <label class="sv-form-label required">公告标题</label>
        <input v-model="form.title" class="sv-input" placeholder="请输入公告标题" />
      </div>
      <div class="sv-form-group">
        <label class="sv-form-label">分类</label>
        <select v-model.number="form.type" class="sv-select">
          <option v-for="(label, val) in typeMap" :key="val" :value="Number(val)">{{ label }}</option>
        </select>
      </div>
      <div class="sv-form-group">
        <label class="sv-form-label required">是否置顶</label>
        <div class="sv-segmented">
          <button type="button" class="sv-segmented-btn" :class="{ active: form.isTop === 0 }" @click="form.isTop = 0">常规</button>
          <button type="button" class="sv-segmented-btn" :class="{ active: form.isTop === 1 }" @click="form.isTop = 1">置顶</button>
        </div>
      </div>
      <div class="sv-form-group">
        <label class="sv-form-label required">公告正文</label>
        <textarea v-model="form.content" class="sv-textarea" rows="8" placeholder="请输入公告正文内容"></textarea>
      </div>
      <p v-if="formError" class="sv-alert">{{ formError }}</p>

      <template #footer>
        <button type="button" class="sv-btn sv-btn--secondary" @click="closeForm">取消</button>
        <button type="button" class="sv-btn sv-btn--primary" :disabled="saving" @click="submitForm">
          {{ saving ? "保存中..." : editId ? "保存修改" : "提交审核" }}
        </button>
      </template>
    </SlideDrawer>
  </div>
</template>

<style scoped>
.announce-manage { display: grid; gap: 14px; }
.announce-manage .sv-manager-head { margin-bottom: 0; }
.announce-manage .sv-filter-bar { margin-bottom: 0; }
.title-cell { max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.col-actions { display: flex; justify-content: flex-end; gap: 4px; }
.danger-btn { color: var(--status-danger); }
</style>
