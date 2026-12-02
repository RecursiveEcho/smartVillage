<script setup>
import { onMounted, ref } from "vue";

import {
  fetchCadreFeatureDetail,
  fetchCadreFeaturePage,
  updateCadreFeature,
} from "@/services/feature.api";
import { showFlash } from "@/shared/ui/flash";
import { formatDate } from "@/shared/utils/format";
import SlideDrawer from "@/shared/ui/SlideDrawer.vue";

const rows = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 10;

const FEATURE_TYPES = [
  { value: "scenery", label: "风光" },
  { value: "product", label: "特产" },
  { value: "culture", label: "文化" },
  { value: "history", label: "历史" },
];

const showDetail = ref(false);
const showEdit = ref(false);
const detailData = ref(null);
const editForm = ref({ title: "", content: "", type: "scenery", cover: "", video: "", images: "" });
const editId = ref(null);
const editError = ref("");
const saving = ref(false);

async function load(page = 1) {
  loading.value = true;
  try {
    const data = await fetchCadreFeaturePage({ current: page, size });
    rows.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

async function viewDetail(r) {
  try {
    detailData.value = await fetchCadreFeatureDetail(r.id);
    showDetail.value = true;
  } catch {
    showFlash("加载详情失败");
  }
}

async function openEdit(r) {
  editId.value = r.id;
  editError.value = "";
  showEdit.value = true;
  try {
    const detail = await fetchCadreFeatureDetail(r.id);
    editForm.value = {
      title: detail.title || "",
      content: detail.content || "",
      type: detail.type || "scenery",
      cover: detail.cover || "",
      video: detail.video || "",
      images: detail.images || "",
    };
  } catch {
    editForm.value = {
      title: r.title || "",
      content: r.content || "",
      type: r.type || "scenery",
      cover: r.cover || "",
      video: r.video || "",
      images: r.images || "",
    };
  }
}

async function submitEdit() {
  editError.value = "";
  if (!editForm.value.title.trim()) { editError.value = "请输入标题"; return; }
  if (!editForm.value.content.trim()) { editError.value = "请输入内容"; return; }
  if (!editForm.value.cover.trim()) { editError.value = "请填写封面 URL"; return; }
  if (!editForm.value.type) { editError.value = "请选择类型"; return; }

  saving.value = true;
  try {
    await updateCadreFeature(editId.value, {
      title: editForm.value.title.trim(),
      content: editForm.value.content.trim(),
      type: editForm.value.type,
      cover: editForm.value.cover.trim(),
      video: editForm.value.video.trim() || undefined,
      images: editForm.value.images.trim() || undefined,
    });
    showFlash("乡村风采已更新");
    showEdit.value = false;
    load(current.value);
  } catch (e) {
    editError.value = e?.message || "保存失败";
  } finally {
    saving.value = false;
  }
}

onMounted(() => load());
</script>

<template>
  <div>
    <div class="sv-manager-head">
      <div>
        <h2>风采管理</h2>
        <p>发布和管理乡村建设风貌展示，保持图片和正文质量。</p>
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
              <th>状态</th>
              <th>创建时间</th>
              <th class="col-actions">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in rows" :key="r.id">
              <td class="col-num">{{ r.id }}</td>
              <td class="title-cell"><strong>{{ r.title }}</strong></td>
              <td><span class="sv-tag" :class="r.status === 1 ? 'sv-tag--approved' : 'sv-tag--pending'">{{ r.status === 1 ? "已发布" : "待审核" }}</span></td>
              <td class="sv-tabular">{{ formatDate(r.createTime) }}</td>
              <td class="col-actions">
                <button type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="viewDetail(r)">查看</button>
                <button type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="openEdit(r)">编辑</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="!rows.length" class="sv-empty">暂无风采数据</div>
    </div>

    <div v-if="pages > 1" class="sv-pager">
      <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
      <span class="sv-pager-current">{{ current }}</span>
      <span class="sv-pager-total">/ {{ pages }}</span>
      <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
    </div>

    <SlideDrawer :open="showDetail" title="风采详情" width="540px" @close="showDetail = false">
      <template v-if="detailData">
        <h4 style="margin: 0 0 12px; font-size: 18px">{{ detailData.title }}</h4>
        <p style="margin: 0; white-space: pre-wrap; line-height: 1.75; color: var(--ink-secondary)">{{ detailData.content || "暂无内容" }}</p>
      </template>
      <template #footer>
        <button type="button" class="sv-btn sv-btn--secondary" @click="showDetail = false">关闭</button>
      </template>
    </SlideDrawer>

    <SlideDrawer :open="showEdit" title="编辑风采" width="560px" @close="showEdit = false">
      <div class="sv-form-group"><label class="sv-form-label required">标题</label><input v-model="editForm.title" class="sv-input" placeholder="请输入标题" /></div>
      <div class="sv-form-group">
        <label class="sv-form-label required">类型</label>
        <select v-model="editForm.type" class="sv-select">
          <option v-for="item in FEATURE_TYPES" :key="item.value" :value="item.value">{{ item.label }}</option>
        </select>
      </div>
      <div class="sv-form-group"><label class="sv-form-label required">封面 URL</label><input v-model="editForm.cover" class="sv-input" placeholder="请输入封面图片地址" /></div>
      <div class="sv-form-group"><label class="sv-form-label required">内容</label><textarea v-model="editForm.content" class="sv-textarea" rows="7" placeholder="请输入内容"></textarea></div>
      <p v-if="editError" class="sv-alert">{{ editError }}</p>
      <template #footer>
        <button type="button" class="sv-btn sv-btn--secondary" @click="showEdit = false">取消</button>
        <button type="button" class="sv-btn sv-btn--primary" :disabled="saving" @click="submitEdit">
          {{ saving ? "保存中..." : "保存修改" }}
        </button>
      </template>
    </SlideDrawer>
  </div>
</template>

<style scoped>
.title-cell { max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
</style>
