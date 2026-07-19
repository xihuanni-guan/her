<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/lib/api'
import type { CompareResponse, CompareLogItem } from '@/types'
import SimilarityBar from '@/components/SimilarityBar.vue'
import {
  UploadFilled,
  Search,
  Location,
  Box,
  Picture,
  ArrowRight,
  RefreshRight,
  Delete,
} from '@element-plus/icons-vue'

const router = useRouter()
const file = ref<File | null>(null)
const previewUrl = ref('')
const result = ref<CompareResponse | null>(null)
const comparing = ref(false)
const history = ref<CompareLogItem[]>([])
const dragOver = ref(false)

const fileInput = ref<HTMLInputElement | null>(null)

function onFileChange(f: File | null) {
  if (!f) return
  if (!/\.(jpg|jpeg|png|bmp|webp)$/i.test(f.name)) {
    ElMessage.warning('仅支持 JPG/PNG/BMP/WEBP 格式')
    return
  }
  file.value = f
  previewUrl.value = URL.createObjectURL(f)
  result.value = null
}

function handleDrop(e: DragEvent) {
  e.preventDefault()
  dragOver.value = false
  const f = e.dataTransfer?.files?.[0]
  if (f) onFileChange(f)
}

function handleFileInput(e: Event) {
  const target = e.target as HTMLInputElement
  const f = target.files?.[0] ?? null
  onFileChange(f)
}

function openPicker() {
  fileInput.value?.click()
}

function clearFile() {
  file.value = null
  previewUrl.value = ''
  result.value = null
  if (fileInput.value) fileInput.value.value = ''
}

async function doCompare() {
  if (!file.value) return
  comparing.value = true
  result.value = null
  try {
    result.value = await api.compareImage(file.value, 6, 0.1)
    ElMessage.success(`比对完成，与 ${result.value.total_compared} 张存量照片对比`)
    await loadHistory()
  } catch (e) {
    ElMessage.error((e as Error).message)
  } finally {
    comparing.value = false
  }
}

async function loadHistory() {
  try {
    history.value = await api.compareHistory(6)
  } catch {
    // ignore
  }
}

function formatTime(iso: string) {
  const d = new Date(iso)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

const hasResult = computed(() => !!result.value && result.value.results.length > 0)

onMounted(loadHistory)
</script>

<template>
  <div class="p-6 space-y-5">
    <!-- 标题 -->
    <div class="flex items-end justify-between animate-fade-up">
      <div>
        <h1 class="font-display text-2xl font-bold tracking-wide mb-1">
          物料比对识别
          <span class="font-mono text-sm font-normal" style="color: var(--app-amber)">/ COMPARE</span>
        </h1>
        <p class="text-xs" style="color: var(--app-text-muted)">
          上传现场物料照片，自动比对备件库并返回相似度最高的候选
        </p>
      </div>
      <el-button @click="loadHistory" :icon="RefreshRight" circle plain size="small" />
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
      <!-- 左侧：上传与预览 -->
      <div class="lg:col-span-5 space-y-4">
        <div
          class="rounded-md border p-5 animate-fade-up"
          style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
        >
          <h2 class="font-display text-sm font-semibold uppercase tracking-wide mb-3 flex items-center gap-2">
            <el-icon :size="14" color="var(--app-amber)"><UploadFilled /></el-icon>
            现场照片
          </h2>

          <!-- 上传区 / 预览区 -->
          <div
            v-if="!previewUrl"
            class="relative scan-line rounded-md border-2 border-dashed flex flex-col items-center justify-center cursor-pointer transition-all py-12"
            :class="dragOver ? 'border-amber-500 bg-amber-500/5' : ''"
            style="border-color: var(--app-border); background-color: var(--app-bg)"
            @dragover.prevent="dragOver = true"
            @dragleave="dragOver = false"
            @drop="handleDrop"
            @click="openPicker"
          >
            <el-icon :size="40" style="color: var(--app-text-dim)"><UploadFilled /></el-icon>
            <p class="mt-3 text-sm" style="color: var(--app-text-muted)">
              拖拽图片到此处 或
              <span style="color: var(--app-amber)">点击选择</span>
            </p>
            <p class="mt-1 text-[11px]" style="color: var(--app-text-dim)">
              支持 JPG / PNG / WEBP
            </p>
            <input
              ref="fileInput"
              type="file"
              accept=".jpg,.jpeg,.png,.bmp,.webp"
              class="hidden"
              @change="handleFileInput"
            />
          </div>

          <div v-else class="relative rounded-md overflow-hidden border" style="border-color: var(--app-border-soft)">
            <img :src="previewUrl" class="w-full object-contain max-h-72" />
            <button
              class="absolute top-2 right-2 w-8 h-8 rounded flex items-center justify-center"
              style="background: rgba(10,13,18,0.8); color: #f87171"
              @click="clearFile"
            >
              <el-icon :size="16"><Delete /></el-icon>
            </button>
            <div
              v-if="comparing"
              class="absolute inset-0 scan-line flex items-center justify-center"
              style="background: rgba(10,13,18,0.5)"
            >
              <div class="text-center">
                <el-icon :size="32" color="var(--app-amber)" class="is-loading"><RefreshRight /></el-icon>
                <p class="mt-2 font-mono text-xs" style="color: var(--app-amber)">
                  特征提取中...
                </p>
              </div>
            </div>
          </div>

          <!-- 比对按钮 -->
          <div class="mt-4 flex gap-2">
            <el-button
              type="primary"
              size="large"
              class="!flex-1"
              :loading="comparing"
              :disabled="!file"
              :icon="Search"
              @click="doCompare"
            >
              {{ comparing ? '比对中...' : '开始比对' }}
            </el-button>
            <el-button v-if="file" size="large" plain @click="clearFile" :icon="Delete">
              清除
            </el-button>
          </div>
        </div>

        <!-- 比对记录 -->
        <div
          v-if="history.length"
          class="rounded-md border p-5 animate-fade-up"
          style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
        >
          <h2 class="font-display text-sm font-semibold uppercase tracking-wide mb-3">
            最近比对
          </h2>
          <div class="space-y-2">
            <button
              v-for="log in history"
              :key="log.id"
              class="w-full flex items-center gap-3 p-2 rounded border transition-all hover:border-amber-500/40"
              style="background-color: var(--app-bg); border-color: var(--app-border-soft)"
              @click="log.matched_material && router.push(`/materials/${log.matched_material.id}`)"
            >
              <img
                :src="log.uploaded_url"
                class="w-12 h-12 rounded object-cover shrink-0"
                style="border: 1px solid var(--app-border)"
              />
              <div class="flex-1 min-w-0 text-left">
                <div class="flex items-center justify-between">
                  <span class="text-[10px] font-mono" style="color: var(--app-text-dim)">
                    {{ formatTime(log.created_at) }}
                  </span>
                  <span class="font-mono text-xs font-semibold" style="color: var(--app-amber)">
                    {{ Math.round(log.score * 100) }}%
                  </span>
                </div>
                <div class="text-xs truncate mt-0.5" style="color: var(--app-text)">
                  {{ log.matched_material?.name || '未匹配到备件' }}
                </div>
              </div>
            </button>
          </div>
        </div>
      </div>

      <!-- 右侧：比对结果 -->
      <div class="lg:col-span-7">
        <div
          class="rounded-md border p-5 animate-fade-up min-h-[400px]"
          style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
        >
          <div class="flex items-center justify-between mb-4">
            <h2 class="font-display text-sm font-semibold uppercase tracking-wide">
              比对结果
            </h2>
            <span v-if="result" class="text-[10px] font-mono" style="color: var(--app-text-dim)">
              对比 {{ result.total_compared }} 张 · 返回 {{ result.results.length }} 项
            </span>
          </div>

          <!-- 加载骨架 -->
          <div v-if="comparing" class="space-y-3">
            <div
              v-for="i in 4"
              :key="i"
              class="h-24 rounded animate-pulse"
              style="background-color: var(--app-bg)"
            ></div>
          </div>

          <!-- 结果列表 -->
          <div v-else-if="hasResult" class="space-y-3 stagger">
            <div
              v-for="(item, idx) in result!.results"
              :key="item.material.id"
              class="group rounded-md border p-3 flex gap-4 cursor-pointer hover-card relative overflow-hidden"
              style="background-color: var(--app-bg); border-color: var(--app-border-soft)"
              @click="router.push(`/materials/${item.material.id}`)"
            >
              <!-- 排名 -->
              <div class="shrink-0 w-10 flex flex-col items-center justify-center">
                <span
                  class="font-display font-bold text-2xl leading-none"
                  :style="{ color: idx === 0 ? 'var(--app-amber)' : 'var(--app-text-dim)' }"
                >
                  {{ String(idx + 1).padStart(2, '0') }}
                </span>
                <span class="text-[9px] uppercase tracking-wider" style="color: var(--app-text-dim)">
                  RANK
                </span>
              </div>

              <!-- 候选缩略图 -->
              <div class="shrink-0 w-20 h-20 rounded overflow-hidden border relative" style="border-color: var(--app-border)">
                <img :src="item.photo_url" class="w-full h-full object-cover" />
                <span
                  v-if="idx === 0"
                  class="absolute top-0 left-0 right-0 text-center text-[9px] font-mono py-0.5"
                  style="background: var(--app-amber); color: #0a0d12"
                >
                  最佳匹配
                </span>
              </div>

              <!-- 信息 -->
              <div class="flex-1 min-w-0 flex flex-col justify-between">
                <div>
                  <div class="flex items-center gap-2 mb-1">
                    <span class="code-tag !text-[10px]">{{ item.material.code }}</span>
                    <span
                      v-if="item.material.category"
                      class="px-1.5 py-0.5 rounded text-[10px]"
                      style="background: var(--app-surface-2); color: var(--app-text-dim)"
                    >
                      {{ item.material.category }}
                    </span>
                  </div>
                  <h3 class="text-sm font-medium truncate">{{ item.material.name }}</h3>
                  <div class="flex items-center gap-3 mt-1 text-[11px]" style="color: var(--app-text-muted)">
                    <span class="flex items-center gap-1">
                      <el-icon :size="10"><Box /></el-icon>
                      <span class="font-mono">{{ item.material.model || '—' }}</span>
                    </span>
                    <span class="flex items-center gap-1">
                      <el-icon :size="10"><Location /></el-icon>
                      <span class="truncate">{{ item.material.location || '未指定' }}</span>
                    </span>
                  </div>
                </div>
                <div class="mt-2">
                  <SimilarityBar :score="item.score" />
                </div>
              </div>

              <!-- 库存 -->
              <div class="shrink-0 flex flex-col items-end justify-center pr-1">
                <span class="text-[10px] uppercase tracking-wider" style="color: var(--app-text-dim)">
                  库存
                </span>
                <span
                  class="font-mono font-bold text-xl"
                  :style="{
                    color: item.material.stock_quantity <= item.material.low_stock_threshold
                      ? '#ef4444'
                      : '#10b981',
                  }"
                >
                  {{ item.material.stock_quantity }}
                </span>
                <el-icon class="mt-1 opacity-0 group-hover:opacity-100 transition-opacity" :size="12" color="var(--app-amber)">
                  <ArrowRight />
                </el-icon>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-else class="flex flex-col items-center justify-center py-20">
            <el-icon :size="56" style="color: var(--app-text-dim)"><Picture /></el-icon>
            <p class="mt-4 text-sm" style="color: var(--app-text-muted)">
              上传现场照片后开始比对
            </p>
            <p class="mt-1 text-[11px]" style="color: var(--app-text-dim)">
              系统将自动提取图像特征并与备件库匹配
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
