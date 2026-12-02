<script setup>
import { onMounted, ref } from "vue";
import { Plus } from "lucide-vue-next";

import {
  createCadreUser,
  deleteAdminUser,
  getAdminUserPage,
  updateUserStatus,
} from "@/services/admin.api";
import { showFlash } from "@/shared/ui/flash";
import { formatDate } from "@/shared/utils/format";
import SlideDrawer from "@/shared/ui/SlideDrawer.vue";

const rows = ref([]);
const loading = ref(false);
const current = ref(1);
const pages = ref(1);
const size = 10;

const emptyCreateForm = () => ({ username: "", password: "", phone: "", avatar: "" });
const showCreate = ref(false);
const createForm = ref(emptyCreateForm());
const createLoading = ref(false);
const createError = ref("");

async function load(page = 1) {
  loading.value = true;
  try {
    const data = await getAdminUserPage({ current: page, size });
    rows.value = data.records ?? [];
    current.value = Number(data.current) || page;
    pages.value = Number(data.pages) || 1;
  } catch {
    rows.value = [];
  } finally {
    loading.value = false;
  }
}

async function toggleStatus(row) {
  const next = row.status === 1 ? 0 : 1;
  const label = next === 0 ? "禁用" : "启用";
  if (!confirm(`确认${label}用户「${row.username}」？`)) return;
  try {
    await updateUserStatus(row.id, next);
    showFlash(`已${label}用户`);
    await load(current.value);
  } catch (e) {
    showFlash(e?.message || "操作失败");
  }
}

async function removeUser(row) {
  if (!confirm(`确认删除用户「${row.username}」？此操作不可恢复。`)) return;
  try {
    await deleteAdminUser(row.id);
    showFlash("用户已删除");
    await load(current.value);
  } catch (e) {
    showFlash(e?.message || "删除失败");
  }
}

function openCreate() {
  createForm.value = emptyCreateForm();
  createError.value = "";
  showCreate.value = true;
}

function closeCreate() {
  showCreate.value = false;
  createError.value = "";
}

async function handleCreate() {
  createError.value = "";
  const username = createForm.value.username.trim();
  const password = createForm.value.password;
  const phone = createForm.value.phone.trim();
  const avatar = createForm.value.avatar.trim();

  if (!username || !password) {
    createError.value = "请填写用户名和密码";
    return;
  }
  if (password.length < 6) {
    createError.value = "密码长度至少 6 位";
    return;
  }
  if (!phone) {
    createError.value = "请填写手机号";
    return;
  }
  if (!avatar) {
    createError.value = "请填写头像 URL";
    return;
  }

  createLoading.value = true;
  try {
    await createCadreUser({ username, password, phone, avatar });
    showFlash("村干部账号创建成功");
    closeCreate();
    await load(1);
  } catch (e) {
    createError.value = e?.message || "创建失败";
  } finally {
    createLoading.value = false;
  }
}

const roleMap = { ADMIN: "管理员", CADRE: "村干部", VILLAGER: "村民" };
function roleLabel(r) {
  return roleMap[r] ?? r;
}

onMounted(() => load());
</script>

<template>
  <div>
    <div class="sv-manager-head">
      <div>
        <h2>用户管理</h2>
        <p>管理系统用户及村干部账号，控制账号状态和角色权限。</p>
      </div>
      <button type="button" class="sv-btn sv-btn--primary sv-btn--pill" @click="openCreate">
        <Plus :size="15" />
        <span>新增村干部</span>
      </button>
    </div>

    <div v-if="loading" class="sv-loading-inline"><span class="sv-spinner" /> 加载中...</div>

    <div v-else class="sv-card sv-table-card">
      <div class="sv-table-wrap">
        <table class="sv-table">
          <thead>
            <tr>
              <th class="col-num">ID</th>
              <th>用户名</th>
              <th>角色</th>
              <th>状态</th>
              <th>创建时间</th>
              <th class="col-actions">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in rows" :key="r.id">
              <td class="col-num">{{ r.id }}</td>
              <td><strong>{{ r.username }}</strong></td>
              <td>
                <span
                  class="sv-tag"
                  :class="r.role === 'ADMIN' ? 'sv-tag--approved' : r.role === 'CADRE' ? 'sv-tag--processing' : 'sv-tag--draft'"
                >
                  {{ roleLabel(r.role) }}
                </span>
              </td>
              <td>
                <span class="sv-tag" :class="r.status === 1 ? 'sv-tag--approved' : 'sv-tag--rejected'">
                  {{ r.status === 1 ? "正常" : "已禁用" }}
                </span>
              </td>
              <td class="sv-tabular">{{ formatDate(r.createTime) }}</td>
              <td class="col-actions">
                <button type="button" class="sv-btn sv-btn--ghost sv-btn--sm" @click="toggleStatus(r)">
                  {{ r.status === 1 ? "禁用" : "启用" }}
                </button>
                <button
                  v-if="r.role !== 'ADMIN'"
                  type="button"
                  class="sv-btn sv-btn--ghost sv-btn--sm"
                  style="color: var(--status-danger)"
                  @click="removeUser(r)"
                >
                  删除
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="!rows.length" class="sv-empty">暂无用户数据</div>
    </div>

    <div v-if="pages > 1" class="sv-pager">
      <button :disabled="current <= 1" @click="load(current - 1)">上一页</button>
      <span class="sv-pager-current">{{ current }}</span>
      <span class="sv-pager-total">/ {{ pages }}</span>
      <button :disabled="current >= pages" @click="load(current + 1)">下一页</button>
    </div>

    <SlideDrawer
      :open="showCreate"
      title="新增村干部账号"
      subtitle="创建后即可登录干部工作台处理工单、公告与村务台账"
      width="460px"
      @close="closeCreate"
    >
      <div class="sv-form-group">
        <label class="sv-form-label required">用户名</label>
        <input v-model="createForm.username" class="sv-input" placeholder="请输入用户名" />
      </div>
      <div class="sv-form-group">
        <label class="sv-form-label required">登录密码</label>
        <input v-model="createForm.password" type="password" class="sv-input" placeholder="至少 6 位" />
      </div>
      <div class="sv-form-group">
        <label class="sv-form-label required">联系电话</label>
        <input v-model="createForm.phone" class="sv-input" placeholder="请输入手机号" />
      </div>
      <div class="sv-form-group">
        <label class="sv-form-label required">头像 URL</label>
        <input v-model="createForm.avatar" class="sv-input" placeholder="请输入头像图片地址" />
      </div>
      <p v-if="createError" class="sv-alert">{{ createError }}</p>

      <template #footer>
        <button type="button" class="sv-btn sv-btn--secondary" @click="closeCreate">取消</button>
        <button type="button" class="sv-btn sv-btn--primary" :disabled="createLoading" @click="handleCreate">
          {{ createLoading ? "创建中..." : "确认创建" }}
        </button>
      </template>
    </SlideDrawer>
  </div>
</template>
