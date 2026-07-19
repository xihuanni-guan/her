<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/lib/api'
import type { Stats } from '@/types'
import StatCard from '@/components/StatCard.vue'
import {
  Box,
  Picture,
  WarningFilled,
  Search,
  ArrowRight,
  Location,
} from '@element-plus/icons-vue'

const router = useRouter()
const stats = ref<Stats | null>(null)
const loading = ref(true)

const maxCategoryCount = computed(() => {
  if (!stats.value?.category_distribution.length) return 1
  return Math.max(...stats.value.category_distribution.map((c) => c.count))
})

async function load() {
  loading.value = true
  try {
    stats.value = await api.getStats()
  } catch (e) {
    ElMessage.error((e as Error).message)
  } finally {
    loading.value = false
  }
}

function formatTime(iso: string) {
  const d = new Date(iso)
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

onMounted(load)
</script>

<template>
  <div class="p-6 space-y-6">
    <!-- 顶部标语 -->
    <div class="flex items-end justify-between animate-fade-up">
      <div>
        <h1 class="font-display text-2xl font-bold tracking-wide mb-1">
          系统概览
          <span class="font-mono text-sm font-normal" style="color: var(--app-amber)">/ DASHBOARD</span>
        </h1>
        <p class="text-xs" style="color: var(--app-text-muted)">
          实时监控备件库存与比对识别状态 · 数据自动同步
        </p>
      </div>
      <div class="flex gap-2">
        <el-button @click="load" icon="RefreshRight" :loading="loading" plain size="small">
          刷新
        </el-button>
        <el-button type="primary" @click="router.push('/compare')" :icon="Search">
          立即比对
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 stagger">
      <StatCard
        label="备件总数"
        :value="stats?.total_materials ?? 0"
        suffix="件"
        icon="Box"
        accent="amber"
        hint="SKU 数量"
      />
      <StatCard
        label="存量照片"
        :value="stats?.total_photos ?? 0"
        suffix="张"
        icon="Picture"
        accent="blue"
        hint="用于特征比对"
      />
      <StatCard
        label="低库存预警"
        :value="stats?.low_stock_count ?? 0"
        suffix="项"
        icon="WarningFilled"
        accent="red"
        hint="低于安全阈值"
      />
      <StatCard
        label="今日比对"
        :value="stats?.today_compare_count ?? 0"
        suffix="次"
        icon="Search"
        accent="green"
        hint="现场查找记录"
      />
    </div>

    <!-- 主体两栏 -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- 分类分布 -->
      <div
        class="lg:col-span-2 rounded-md border p-5 animate-fade-up"
        style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
      >
        <div class="flex items-center justify-between mb-4">
          <h2 class="font-display text-sm font-semibold tracking-wide uppercase">
            分类分布
          </h2>
          <span class="text-[10px] font-mono" style="color: var(--app-text-dim)">
            BY CATEGORY
          </span>
        </div>

        <div v-loading="loading" class="space-y-2.5">
          <div
            v-for="cat in stats?.category_distribution"
            :key="cat.category"
            class="flex items-center gap-3 group"
          >
            <span
              class="w-20 text-xs text-right truncate shrink-0"
              style="color: var(--app-text-muted)"
              :title="cat.category"
            >
              {{ cat.category }}
            </span>
            <div class="flex-1 h-6 rounded-sm overflow-hidden relative" style="background-color: var(--app-bg)">
              <div
                class="h-full rounded-sm transition-all duration-700 ease-out flex items-center justify-end pr-2"
                :style="{
                  width: `${(cat.count / maxCategoryCount) * 100}%`,
                  background: 'linear-gradient(90deg, rgba(245,158,11,0.3), var(--app-amber))',
                }"
              >
                <span class="font-mono text-[11px] font-semibold" style="color: #0a0d12">
                  {{ cat.count }}
                </span>
              </div>
            </div>
          </div>
          <div
            v-if="!loading && !stats?.category_distribution.length"
            class="text-center py-8 text-sm"
            style="color: var(--app-text-dim)"
          >
            暂无分类数据
          </div>
        </div>
      </div>

      <!-- 低库存预警 -->
      <div
        class="rounded-md border p-5 animate-fade-up"
        style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
      >
        <div class="flex items-center justify-between mb-4">
          <h2 class="font-display text-sm font-semibold tracking-wide uppercase flex items-center gap-2">
            <el-icon :size="14" color="#ef4444"><WarningFilled /></el-icon>
            低库存预警
          </h2>
          <span class="text-[10px] font-mono" style="color: var(--app-text-dim)">
            ALERT
          </span>
        </div>

        <div v-loading="loading" class="space-y-2">
          <button
            v-for="m in stats?.low_stock_materials"
            :key="m.id"
            @click="router.push(`/materials/${m.id}`)"
            class="w-full text-left p-2.5 rounded border transition-all hover:border-amber-500/40 group"
            style="background-color: var(--app-bg); border-color: var(--app-border-soft)"
          >
            <div class="flex items-center justify-between mb-1">
              <span class="code-tag !text-[10px] !px-1.5">{{ m.code }}</span>
              <span class="font-mono text-xs font-semibold" style="color: #f87171">
                余 {{ m.stock_quantity }}
              </span>
            </div>
            <div class="text-xs truncate" style="color: var(--app-text)">
              {{ m.name }}
            </div>
          </button>
          <div
            v-if="!loading && !stats?.low_stock_materials.length"
            class="text-center py-8 text-sm"
            style="color: var(--app-text-dim)"
          >
            库存充足
          </div>
        </div>
      </div>
    </div>

    <!-- 最近比对 -->
    <div
      class="rounded-md border p-5 animate-fade-up"
      style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
    >
      <div class="flex items-center justify-between mb-4">
        <h2 class="font-display text-sm font-semibold tracking-wide uppercase">
          最近比对记录
        </h2>
        <el-button text size="small" @click="router.push('/compare')">
          前往比对 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>

      <div v-loading="loading">
        <div v-if="stats?.recent_compares.length" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          <div
            v-for="log in stats.recent_compares"
            :key="log.id"
            class="flex items-center gap-3 p-3 rounded border"
            style="background-color: var(--app-bg); border-color: var(--app-border-soft)"
          >
            <img
              :src="log.uploaded_url"
              class="w-14 h-14 rounded object-cover shrink-0"
              style="border: 1px solid var(--app-border)"
            />
            <div class="flex-1 min-w-0">
              <div class="flex items-center justify-between mb-0.5">
                <span class="text-[10px] font-mono" style="color: var(--app-text-dim)">
                  {{ formatTime(log.created_at) }}
                </span>
                <span class="font-mono text-xs font-semibold" style="color: var(--app-amber)">
                  {{ Math.round(log.score * 100) }}%
                </span>
              </div>
              <div v-if="log.matched_material" class="text-xs truncate" style="color: var(--app-text)">
                {{ log.matched_material.name }}
              </div>
              <div v-else class="text-xs" style="color: var(--app-text-dim)">未匹配</div>
              <div v-if="log.matched_material" class="flex items-center gap-1 text-[10px] mt-0.5" style="color: var(--app-text-dim)">
                <el-icon :size="9"><Location /></el-icon>
                <span class="truncate">{{ log.matched_material.location }}</span>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="text-center py-12">
          <el-icon :size="40" style="color: var(--app-text-dim)"><Search /></el-icon>
          <p class="mt-3 text-sm" style="color: var(--app-text-dim)">暂无比对记录</p>
          <el-button type="primary" class="mt-3" @click="router.push('/compare')">
            开始第一次比对
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>
