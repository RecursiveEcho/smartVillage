<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink, useRouter } from "vue-router";
import {
  ArrowRight,
  ArrowUpRight,
  Bot,
  CheckCircle2,
  ChevronRight,
  ClipboardList,
  Database,
  FileCheck2,
  Landmark,
  Search,
  ShieldCheck,
  Sparkles,
  UserCheck,
  XCircle,
} from "lucide-vue-next";

import villageEditorialImg from "@/assets/village-editorial.png";
import { checkAiHealth } from "@/services/ai.api";
import { getHotAnnouncements } from "@/services/announcement.api";
import { fetchFeaturePage } from "@/services/feature.api";
import { fetchPublicAffairPage } from "@/services/villageAffair.api";
import { formatDate } from "@/shared/utils/format";

const router = useRouter();

const aiQuery = ref("");
const aiOnline = ref(false);
const aiChecked = ref(false);
const hotAnnouncements = ref([]);
const hotLoading = ref(true);
const features = ref([]);
const affairs = ref([]);
const editorialImgBroken = ref(false);

// Interactive AI Verification Sandbox Tab ("valid" | "unpublished")
const demoVerifyMode = ref("valid");
// Interactive Role Matrix Tab ("VILLAGER" | "CADRE" | "ADMIN")
const activeRoleTab = ref("CADRE");

const sampleQuestions = [
  "防汛隐患排查通知的主要要求是什么？",
  "村集体收支公示有哪些关键明细？",
  "下架后的公告还会被 AI 引用吗？",
];

const roleModulesMap = {
  VILLAGER: {
    summary: "村民自助端 · 移动优先",
    entry: "/village",
    entryLabel: "打开村民中心",
    items: [
      { title: "提交民生工单", desc: "支持本地草稿自动保存与问题分类", to: "/village/tickets/new" },
      { title: "我的工单进度", desc: "追踪待受理、处理中与办结说明", to: "/village/tickets" },
      { title: "AI 公告实时问答", desc: "口语提问并直达后端核验原文", to: "/assistant" },
      { title: "我的公开留言", desc: "查看个人提交的咨询与干部答复", to: "/village/messages" },
    ],
  },
  CADRE: {
    summary: "村干部工作台 · 高效台账与审批",
    entry: "/cadre",
    entryLabel: "打开干部工作台",
    items: [
      { title: "公告发布与审核", desc: "全部 / 待审核 / 审核历史与一键上下架", to: "/cadre/announcements" },
      { title: "民生工单办理", desc: "侧滑抽屉审阅详情、受理、办结与关闭", to: "/cadre/tickets" },
      { title: "人口底册台账", desc: "按户号、成员关系、住址维护常住人口", to: "/cadre/population" },
      { title: "房屋与土地台账", desc: "地块、面积、权利人与权证信息管理", to: "/cadre/house-land" },
      { title: "党建组织信息", desc: "党组织架构、书记、党员人数维护", to: "/cadre/party" },
      { title: "公示事项与风采", desc: "村务公开审核、风采图文与媒体库", to: "/cadre/affairs" },
    ],
  },
  ADMIN: {
    summary: "管理员控制台 · 账号与权限治理",
    entry: "/admin",
    entryLabel: "打开管理后台",
    items: [
      { title: "用户与权限列表", desc: "检索系统用户并管控账号启停状态", to: "/admin/users" },
      { title: "创建村干部账号", desc: "分配村干部工作台权限与基础资料", to: "/admin/users" },
      { title: "全站运行概览", desc: "汇总用户规模、公开公告与媒体资产", to: "/admin" },
      { title: "AI 核验链路巡检", desc: "实时验证公开公告状态同步与响应", to: "/assistant" },
    ],
  },
};

const activeRoleData = computed(() => roleModulesMap[activeRoleTab.value]);

function submitSpotlightQuery(preset) {
  const q = (typeof preset === "string" ? preset : aiQuery.value).trim();
  if (!q) {
    router.push("/assistant");
    return;
  }
  router.push({ path: "/assistant", query: { q } });
}

onMounted(async () => {
  const [healthRes, hotRes, featRes, affairRes] = await Promise.allSettled([
    checkAiHealth(),
    getHotAnnouncements({ size: 5 }),
    fetchFeaturePage({ current: 1, size: 3 }),
    fetchPublicAffairPage({ current: 1, size: 3 }),
  ]);

  aiChecked.value = true;
  aiOnline.value = healthRes.status === "fulfilled" && healthRes.value?.status === "ok";
  hotAnnouncements.value = hotRes.status === "fulfilled" ? hotRes.value ?? [] : [];
  hotLoading.value = false;
  features.value = featRes.status === "fulfilled" ? featRes.value?.records ?? [] : [];
  affairs.value = affairRes.status === "fulfilled" ? affairRes.value?.records ?? [] : [];
});
</script>

<template>
  <div class="flagship-home">
    <!-- Act 1: Monumental Opening + Spotlight AI Command Bar -->
    <section class="hero-stage">
      <div class="hero-stage-inner">
        <h1 class="hero-display">
          村务公开、民生办结、实时核验，<span class="hero-nowrap">一处掌控。</span>
        </h1>
        <p class="hero-lead">
          基于 Spring Boot 11 个微服务模块与 Chroma + Java 后端实时核验打造的智慧乡村全栈工作台。
        </p>

        <form class="spotlight-bar" @submit.prevent="submitSpotlightQuery()">
          <span class="spotlight-status" :class="aiOnline ? 'is-online' : 'is-offline'" :title="aiOnline ? 'FastAPI AI 核验在线' : 'AI 服务未启动'">
            <i class="status-dot" />
            <span>{{ aiChecked ? (aiOnline ? "AI 核验在线" : "AI 服务离线") : "检测中" }}</span>
          </span>
          <Search :size="17" :stroke-width="1.9" class="spotlight-icon" />
          <input
            v-model="aiQuery"
            type="text"
            class="spotlight-input"
            placeholder="输入村务或政策问题，实时核验最新公告…"
            aria-label="AI 公告实时核验提问"
          />
          <button type="submit" class="sv-btn sv-btn--primary sv-btn--pill spotlight-submit">
            <span>核验提问</span>
            <ArrowRight :size="14" :stroke-width="2.1" />
          </button>
        </form>

        <div class="spotlight-chips">
          <button
            v-for="q in sampleQuestions"
            :key="q"
            type="button"
            class="prompt-chip"
            @click="submitSpotlightQuery(q)"
          >
            <Sparkles :size="12" :stroke-width="2" />
            <span>{{ q }}</span>
          </button>
        </div>

        <div class="hero-quick-links">
          <RouterLink to="/village/tickets/new" class="sv-btn sv-btn--accent sv-btn--pill">
            提交民生工单
          </RouterLink>
          <RouterLink to="/login" class="sv-btn sv-btn--secondary sv-btn--pill">
            演示账号登录（villager / cadre / admin）
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- Act 2: Asymmetric 12-Col Bento Control Hub -->
    <section class="bento-hub" aria-label="核心能力交互中枢">
      <div class="bento-grid">
        <!-- Row 1 Left (7 cols): Dark Obsidian Interactive AI Verification Showcase -->
        <article class="bento-tile bento-obsidian span-7">
          <div class="bento-head">
            <div>
              <h2>AI 公告实时核验链路</h2>
              <p>哪怕向量库尚未重新同步，回答前依然实时回调 Java 接口校验公告状态与最新正文。</p>
            </div>
            <div class="obsidian-switch" role="tablist" aria-label="核验状态演示切换">
              <button
                type="button"
                role="tab"
                :aria-selected="demoVerifyMode === 'valid'"
                :class="{ active: demoVerifyMode === 'valid' }"
                @click="demoVerifyMode = 'valid'"
              >
                正常有效公告
              </button>
              <button
                type="button"
                role="tab"
                :aria-selected="demoVerifyMode === 'unpublished'"
                :class="{ active: demoVerifyMode === 'unpublished' }"
                @click="demoVerifyMode = 'unpublished'"
              >
                干部下架后
              </button>
            </div>
          </div>

          <div class="pipeline-track">
            <div class="pipeline-node">
              <Database :size="15" :stroke-width="1.9" />
              <div>
                <strong>Chroma 向量召回</strong>
                <span>语义匹配候选公告片段</span>
              </div>
            </div>
            <ArrowRight :size="15" class="pipeline-arrow" />
            <div class="pipeline-node is-highlight">
              <ShieldCheck :size="15" :stroke-width="1.9" />
              <div>
                <strong>Java 后端实时核验</strong>
                <span class="sv-mono">GET /announcements/:id</span>
              </div>
            </div>
            <ArrowRight :size="15" class="pipeline-arrow" />
            <div class="pipeline-node" :class="demoVerifyMode === 'valid' ? 'is-ok' : 'is-blocked'">
              <CheckCircle2 v-if="demoVerifyMode === 'valid'" :size="15" :stroke-width="2" />
              <XCircle v-else :size="15" :stroke-width="2" />
              <div>
                <strong>{{ demoVerifyMode === "valid" ? "status = 1 · 允许引用" : "status ≠ 1 · 拦截旧切片" }}</strong>
                <span>{{ demoVerifyMode === "valid" ? "返回依据正文与原文链接" : "明确拒答，不依据过期内容" }}</span>
              </div>
            </div>
          </div>

          <div class="obsidian-preview">
            <template v-if="demoVerifyMode === 'valid'">
              <div class="preview-badge is-ok">实时核验通过 · 证据可追溯</div>
              <p>
                “受连续降雨影响，请各组长于本周内完成沟渠、边坡和危旧房排查，并将结果上报村委会。” —— 附带可点击来源 <code>/announcements/1</code>
              </p>
            </template>
            <template v-else>
              <div class="preview-badge is-blocked">已触发核验拒答 · 零幻觉</div>
              <p>
                干部在工作台下架某公告后，即使本地 Chroma 索引暂未重建，工具调用在核验阶段发现 <code>status = 3</code> 后立即剔除，向村民明确反馈“当前无仍处于发布状态的依据”。
              </p>
            </template>
          </div>

          <div class="obsidian-foot">
            <span class="sv-mono">POST /ai/chat · session_id 多轮上下文</span>
            <RouterLink to="/assistant" class="obsidian-cta">
              <span>打开 AI 对话台</span>
              <ArrowUpRight :size="14" />
            </RouterLink>
          </div>
        </article>

        <!-- Row 1 Right (5 cols): Live Hot Announcements Linear Stream -->
        <article class="bento-tile bento-white span-5">
          <div class="bento-head">
            <div>
              <h2>最新公开公告</h2>
              <p>与后端列表/详情缓存联动实时读取</p>
            </div>
            <RouterLink to="/announcements" class="inline-link">
              <span>全部公告</span>
              <ArrowRight :size="13" />
            </RouterLink>
          </div>

          <div v-if="hotLoading" class="sv-loading-inline">
            <span class="sv-spinner" /> 同步公告中...
          </div>
          <div v-else-if="hotAnnouncements.length" class="notice-stream">
            <RouterLink
              v-for="item in hotAnnouncements"
              :key="item.id"
              :to="`/announcements/${item.id}`"
              class="stream-row"
            >
              <div class="stream-main">
                <span class="stream-title">{{ item.title }}</span>
                <time class="sv-tabular">{{ formatDate(item.publishTime || item.createTime) }}</time>
              </div>
              <div class="stream-right">
                <span v-if="Number(item.isTop) === 1" class="sv-tag sv-tag--disabled">置顶</span>
                <ChevronRight :size="15" class="stream-chevron" />
              </div>
            </RouterLink>
          </div>
          <div v-else class="sv-empty">暂无已发布公告</div>
        </article>

        <!-- Row 2 Left (5 cols): Villager-to-Cadre Ticket Loop -->
        <article class="bento-tile bento-subtle span-5">
          <div class="bento-head">
            <div>
              <h2>民生工单办理闭环</h2>
              <p>Villager 提单到 Cadre 办结的状态全记录</p>
            </div>
          </div>

          <ol class="loop-stepper">
            <li>
              <span class="step-index sv-mono">01</span>
              <div class="step-copy">
                <strong>村民在线提交诉求</strong>
                <span>支持标题、分类、联系电话与本地草稿自动恢复</span>
              </div>
              <span class="sv-tag sv-tag--pending">待受理</span>
            </li>
            <li>
              <span class="step-index sv-mono">02</span>
              <div class="step-copy">
                <strong>村干部审阅并受理</strong>
                <span>右侧滑出抽屉查看详情并填写受理说明</span>
              </div>
              <span class="sv-tag sv-tag--processing">处理中</span>
            </li>
            <li>
              <span class="step-index sv-mono">03</span>
              <div class="step-copy">
                <strong>办结留痕与结果反馈</strong>
                <span>状态变更即时同步至村民个人工单时间轴</span>
              </div>
              <span class="sv-tag sv-tag--approved">已完成</span>
            </li>
          </ol>

          <div class="loop-actions">
            <RouterLink to="/village/tickets/new" class="sv-btn sv-btn--primary sv-btn--sm">
              村民发起工单
            </RouterLink>
            <RouterLink to="/cadre/tickets" class="sv-btn sv-btn--secondary sv-btn--sm">
              干部工单队列
            </RouterLink>
          </div>
        </article>

        <!-- Row 2 Right (7 cols): Interactive 3-Role Module Index -->
        <article class="bento-tile bento-white span-7">
          <div class="bento-head">
            <div>
              <h2>四角色权限与 11 个业务模块</h2>
              <p>{{ activeRoleData.summary }}</p>
            </div>
            <div class="sv-segmented" role="tablist" aria-label="按角色浏览系统能力">
              <button
                type="button"
                class="sv-segmented-btn"
                :class="{ active: activeRoleTab === 'VILLAGER' }"
                @click="activeRoleTab = 'VILLAGER'"
              >
                村民端
              </button>
              <button
                type="button"
                class="sv-segmented-btn"
                :class="{ active: activeRoleTab === 'CADRE' }"
                @click="activeRoleTab = 'CADRE'"
              >
                村干部端
              </button>
              <button
                type="button"
                class="sv-segmented-btn"
                :class="{ active: activeRoleTab === 'ADMIN' }"
                @click="activeRoleTab = 'ADMIN'"
              >
                管理员
              </button>
            </div>
          </div>

          <div class="module-matrix">
            <RouterLink
              v-for="mod in activeRoleData.items"
              :key="mod.title"
              :to="mod.to"
              class="matrix-item"
            >
              <div>
                <strong>{{ mod.title }}</strong>
                <span>{{ mod.desc }}</span>
              </div>
              <ArrowUpRight :size="14" class="matrix-arrow" />
            </RouterLink>
          </div>

          <div class="matrix-foot">
            <RouterLink :to="activeRoleData.entry" class="inline-link">
              <span>{{ activeRoleData.entryLabel }}</span>
              <ArrowRight :size="13" />
            </RouterLink>
          </div>
        </article>
      </div>
    </section>

    <!-- Act 3: Asymmetric Editorial Showcase Split -->
    <section class="editorial-section">
      <div class="editorial-grid">
        <div class="editorial-visual">
          <img
            v-if="!editorialImgBroken"
            :src="villageEditorialImg"
            alt="现代乡村公共文化驿站与生态梯田"
            @error="editorialImgBroken = true"
          />
          <div v-else class="sv-img-fallback" style="height: 100%">
            <Landmark :size="28" :stroke-width="1.5" />
            <span>智慧乡村公共文化与村务服务空间</span>
          </div>
        </div>

        <div class="editorial-feed">
          <div class="feed-block">
            <div class="feed-head">
              <h2>乡村风采与建设进展</h2>
              <RouterLink to="/features" class="inline-link">全部风采 <ArrowRight :size="13" /></RouterLink>
            </div>
            <div v-if="features.length" class="feed-list">
              <RouterLink
                v-for="f in features"
                :key="f.id"
                :to="`/features/${f.id}`"
                class="feed-row"
              >
                <span class="feed-title">{{ f.title }}</span>
                <span class="feed-meta sv-tabular">{{ formatDate(f.publishTime || f.createTime) }}</span>
              </RouterLink>
            </div>
            <p v-else class="sv-muted">暂无风采记录，可由村干部在工作台发布。</p>
          </div>

          <div class="feed-block">
            <div class="feed-head">
              <h2>村务公开与公示事项</h2>
              <RouterLink to="/affairs" class="inline-link">全部公开 <ArrowRight :size="13" /></RouterLink>
            </div>
            <div v-if="affairs.length" class="feed-list">
              <RouterLink
                v-for="a in affairs"
                :key="a.id"
                :to="`/affairs/${a.id}`"
                class="feed-row"
              >
                <span class="feed-title">{{ a.title }}</span>
                <span class="feed-meta sv-tabular">{{ formatDate(a.publishTime || a.createTime) }}</span>
              </RouterLink>
            </div>
            <p v-else class="sv-muted">暂无公开村务记录。</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Act 4: Compact Flagship Action Banner -->
    <section class="closing-cta">
      <div class="closing-cta-inner">
        <div>
          <h2>准备就绪，可立即按演示剧本全流程体验</h2>
          <p>支持 villager_zhang / cadre_wang / admin 一键切换体验，也可直接测试 AI 公告实时核验。</p>
        </div>
        <div class="closing-actions">
          <RouterLink to="/assistant" class="sv-btn sv-btn--accent sv-btn--pill">
            <Bot :size="15" />
            <span>体验 AI 公告核验</span>
          </RouterLink>
          <RouterLink to="/login" class="sv-btn sv-btn--secondary sv-btn--pill">
            <UserCheck :size="15" />
            <span>前往演示登录</span>
          </RouterLink>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.flagship-home {
  padding-bottom: 64px;
}

/* Act 1: Monumental Opening */
.hero-stage {
  padding: 34px 20px 26px;
  text-align: center;
  background: radial-gradient(75% 65% at 50% 0%, rgba(37, 99, 235, 0.05), transparent 72%);
}

.hero-stage-inner {
  width: min(980px, 100%);
  margin: 0 auto;
}

.hero-display {
  margin: 0;
  font-size: clamp(30px, 4.1vw, 52px);
  line-height: 1.15;
  font-weight: 800;
  letter-spacing: -0.035em;
  color: var(--ink-primary);
  text-wrap: balance;
}

.hero-nowrap {
  white-space: nowrap;
}

.hero-lead {
  margin: 12px auto 0;
  max-width: 640px;
  font-size: 15.5px;
  line-height: 1.65;
  color: var(--ink-secondary);
}

/* Spotlight AI Command Bar */
.spotlight-bar {
  margin: 22px auto 0;
  max-width: 740px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 6px 6px 14px;
  background: var(--surface-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-pill);
  box-shadow: var(--shadow-lg);
  transition: border-color 0.16s ease, box-shadow 0.16s ease;
}

.spotlight-bar:focus-within {
  border-color: var(--accent-cobalt);
  box-shadow: 0 0 0 4px var(--accent-cobalt-soft), var(--shadow-lg);
}

.spotlight-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  font-size: 12px;
  font-weight: 620;
  white-space: nowrap;
  flex-shrink: 0;
}

.spotlight-status.is-online {
  background: var(--status-ok-bg);
  color: var(--status-ok);
}

.spotlight-status.is-offline {
  background: var(--status-warn-bg);
  color: var(--status-warn);
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}

.spotlight-icon {
  color: var(--ink-muted);
  flex-shrink: 0;
}

.spotlight-input {
  flex: 1;
  min-width: 0;
  border: none;
  background: transparent;
  font-size: 14.5px;
  color: var(--ink-primary);
  height: 40px;
}

.spotlight-input:focus {
  outline: none;
}

.spotlight-input::placeholder {
  color: var(--ink-muted);
}

.spotlight-submit {
  min-height: 40px;
  padding: 0 18px;
}

.spotlight-chips {
  margin-top: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 8px;
}

.prompt-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 12px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--border-hairline);
  background: var(--surface-card);
  color: var(--ink-secondary);
  font-size: 12.5px;
  font-weight: 520;
  transition: border-color 0.14s ease, color 0.14s ease, background 0.14s ease;
}

.prompt-chip:hover {
  border-color: var(--border-strong);
  color: var(--ink-primary);
  background: var(--surface-subtle);
}

.hero-quick-links {
  margin-top: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 10px;
}

/* Act 2: Asymmetric Bento Control Hub */
.bento-hub {
  width: min(1200px, calc(100% - 40px));
  margin: 10px auto 0;
}

.bento-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 16px;
}

.span-7 {
  grid-column: span 7;
}

.span-5 {
  grid-column: span 5;
}

.bento-tile {
  border-radius: var(--radius-bento);
  padding: 26px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.bento-white {
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
  box-shadow: var(--shadow-md);
}

.bento-subtle {
  background: var(--surface-subtle);
  border: 1px solid var(--border-hairline);
}

.bento-obsidian {
  background: var(--surface-obsidian);
  color: var(--ink-inverse);
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: var(--shadow-lg);
}

.bento-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
}

.bento-head h2 {
  margin: 0;
  font-size: 19px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.bento-head p {
  margin: 5px 0 0;
  font-size: 13px;
  color: var(--ink-secondary);
}

.bento-obsidian .bento-head p {
  color: rgba(248, 250, 252, 0.65);
}

.obsidian-switch {
  display: inline-flex;
  padding: 3px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.07);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.obsidian-switch button {
  border: none;
  background: transparent;
  color: rgba(248, 250, 252, 0.72);
  font-size: 12.5px;
  font-weight: 560;
  padding: 5px 11px;
  border-radius: 7px;
  transition: background 0.14s ease, color 0.14s ease;
}

.obsidian-switch button.active {
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
  font-weight: 640;
}

.pipeline-track {
  display: grid;
  grid-template-columns: 1fr auto 1fr auto 1fr;
  align-items: center;
  gap: 8px;
}

.pipeline-node {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  padding: 12px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.pipeline-node.is-highlight {
  border-color: rgba(96, 165, 250, 0.45);
  background: rgba(37, 99, 235, 0.16);
}

.pipeline-node.is-ok {
  border-color: rgba(16, 185, 129, 0.45);
  background: rgba(5, 150, 105, 0.16);
}

.pipeline-node.is-blocked {
  border-color: rgba(248, 113, 113, 0.45);
  background: rgba(220, 38, 38, 0.16);
}

.pipeline-node strong {
  display: block;
  font-size: 12.5px;
  line-height: 1.3;
}

.pipeline-node span {
  display: block;
  margin-top: 3px;
  font-size: 11.5px;
  color: rgba(248, 250, 252, 0.68);
}

.pipeline-arrow {
  color: rgba(248, 250, 252, 0.4);
}

.obsidian-preview {
  padding: 16px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.preview-badge {
  display: inline-block;
  font-size: 11.5px;
  font-weight: 650;
  padding: 3px 9px;
  border-radius: var(--radius-pill);
  margin-bottom: 8px;
}

.preview-badge.is-ok {
  background: rgba(16, 185, 129, 0.2);
  color: #6EE7B7;
}

.preview-badge.is-blocked {
  background: rgba(248, 113, 113, 0.2);
  color: #FCA5A5;
}

.obsidian-preview p {
  margin: 0;
  font-size: 13.5px;
  line-height: 1.65;
  color: rgba(248, 250, 252, 0.86);
}

.obsidian-preview code {
  font-family: var(--font-mono);
  font-size: 12px;
  padding: 1px 6px;
  border-radius: 5px;
  background: rgba(255, 255, 255, 0.1);
}

.obsidian-foot {
  margin-top: auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  font-size: 12px;
  color: rgba(248, 250, 252, 0.56);
}

.obsidian-cta {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 7px 14px;
  border-radius: var(--radius-pill);
  background: #ffffff;
  color: var(--ink-primary);
  font-size: 12.5px;
  font-weight: 650;
}

.obsidian-cta:hover {
  background: #E2E8F0;
  color: var(--ink-primary);
}

.inline-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  font-weight: 600;
  color: var(--accent-cobalt);
}

/* Notice Stream */
.notice-stream {
  display: flex;
  flex-direction: column;
}

.stream-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 10px;
  margin: 0 -10px;
  border-radius: 10px;
  border-bottom: 1px solid var(--border-hairline);
  color: var(--ink-primary);
  transition: background 0.12s ease;
}

.stream-row:last-child {
  border-bottom: none;
}

.stream-row:hover {
  background: var(--surface-hover);
  color: var(--ink-primary);
}

.stream-main {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stream-title {
  font-size: 13.5px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.stream-main time {
  font-size: 12px;
  color: var(--ink-muted);
}

.stream-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.stream-chevron {
  color: var(--ink-muted);
}

/* Loop Stepper */
.loop-stepper {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 10px;
}

.loop-stepper li {
  display: grid;
  grid-template-columns: 30px minmax(0, 1fr) auto;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--surface-card);
  border: 1px solid var(--border-hairline);
}

.step-index {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: var(--surface-subtle);
  color: var(--ink-primary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
}

.step-copy strong {
  display: block;
  font-size: 13.5px;
  font-weight: 640;
}

.step-copy span {
  display: block;
  font-size: 12px;
  color: var(--ink-secondary);
}

.loop-actions {
  margin-top: auto;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

/* Interactive Role Module Matrix */
.module-matrix {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.matrix-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 13px 14px;
  border-radius: 12px;
  border: 1px solid var(--border-hairline);
  background: var(--surface-canvas);
  color: var(--ink-primary);
  transition: background 0.14s ease, border-color 0.14s ease;
}

.matrix-item:hover {
  background: var(--surface-card);
  border-color: var(--border-strong);
  color: var(--ink-primary);
}

.matrix-item strong {
  display: block;
  font-size: 13.5px;
  font-weight: 640;
}

.matrix-item span {
  display: block;
  margin-top: 2px;
  font-size: 12px;
  color: var(--ink-secondary);
}

.matrix-arrow {
  color: var(--ink-muted);
  flex-shrink: 0;
}

.matrix-foot {
  margin-top: auto;
  display: flex;
  justify-content: flex-end;
}

/* Act 3: Editorial Split */
.editorial-section {
  width: min(1200px, calc(100% - 40px));
  margin: 44px auto 0;
}

.editorial-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 28px;
  align-items: stretch;
}

.editorial-visual {
  border-radius: var(--radius-bento);
  overflow: hidden;
  border: 1px solid var(--border-hairline);
  background: var(--surface-subtle);
  min-height: 320px;
}

.editorial-visual img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.editorial-feed {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 22px;
  padding: 8px 0;
}

.feed-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border-subtle);
}

.feed-head h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.feed-list {
  display: flex;
  flex-direction: column;
}

.feed-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 11px 0;
  border-bottom: 1px solid var(--border-hairline);
  color: var(--ink-primary);
}

.feed-row:hover .feed-title {
  color: var(--accent-cobalt);
}

.feed-title {
  font-size: 14px;
  font-weight: 560;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.feed-meta {
  font-size: 12px;
  color: var(--ink-muted);
  flex-shrink: 0;
}

/* Act 4: Closing CTA */
.closing-cta {
  width: min(1200px, calc(100% - 40px));
  margin: 44px auto 0;
}

.closing-cta-inner {
  border-radius: var(--radius-bento);
  background: var(--surface-obsidian);
  color: var(--ink-inverse);
  padding: 28px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 20px;
}

.closing-cta-inner h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.closing-cta-inner p {
  margin: 6px 0 0;
  font-size: 13.5px;
  color: rgba(248, 250, 252, 0.7);
}

.closing-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

@media (max-width: 980px) {
  .span-7,
  .span-5 {
    grid-column: span 12;
  }

  .editorial-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .hero-stage {
    padding: 36px 14px 28px;
  }

  .bento-hub,
  .editorial-section,
  .closing-cta {
    width: calc(100% - 28px);
  }

  .spotlight-bar {
    flex-wrap: wrap;
    border-radius: 16px;
    padding: 10px;
  }

  .spotlight-status {
    order: 1;
  }

  .spotlight-submit {
    order: 2;
    margin-left: auto;
  }

  .spotlight-icon {
    display: none;
  }

  .spotlight-input {
    order: 3;
    flex: 0 0 100%;
    border-top: 1px solid var(--border-hairline);
    padding-top: 6px;
  }

  .pipeline-track,
  .module-matrix {
    grid-template-columns: 1fr;
  }

  .pipeline-arrow {
    display: none;
  }

  .bento-tile {
    padding: 20px;
  }

  .closing-cta-inner {
    padding: 22px 20px;
  }
}
</style>
