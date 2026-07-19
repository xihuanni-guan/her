<script setup lang="ts">
import { ref, onMounted, computed, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '@/lib/api'
import type { Material } from '@/types'
import MaterialFormDrawer from '@/components/MaterialFormDrawer.vue'
import {
  ArrowLeft,
  Edit,
  Delete,
  Location,
  Box,
  Star,
  Picture,
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const material = ref<Material | null>(null)
const loading = ref(true)
const previewVisible = ref(false)
const previewIndex = ref(0)
const drawer = reactive({ visible: false, material: null as Material | null })

const materialId = computed(() => Number(route.params.id))

const previewList = computed(() =>
  material.value?.photos.map((p) => p.url) ?? [],
)

const stockStatus = computed(() => {
  if (!material.value) return { color: '#7d8590', label: '—' }
  const m = material.value
  if (m.stock_quantity <= 0) return { color: '#ef4444', label: '缺货' }
  if (m.stock_quantity <= m.low_stock_threshold)
    return { color: '#f59e0b', label: '低库存' }
  return { color: '#10b981', label: '充足' }
})

async function load() {
  loading.value = true
  try {
    material.value = await api.getMaterial(materialId.value)
    drawer.material = material.value
  } catch (e) {
    ElMessage.error((e as Error).message)
    router.push('/materials')
  } finally {
    loading.value = false
  }
}

function openPreview(index: number) {
  previewIndex.value = index
  previewVisible.value = true
}

function openEdit() {
  drawer.material = material.value
  drawer.visible = true
}

function handleSaved() {
  load()
}

async function handleDelete() {
  if (!material.value) return
  try {
    await ElMessageBox.confirm(
      `确认删除备件 ${material.value.code}？`,
      '删除确认',
      {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        center: true,
      },
    )
    await api.deleteMaterial(material.value.id)
    ElMessage.success('已删除')
    router.push('/materials')
  } catch (e) {
    if (e !== 'cancel') ElMessage.error((e as Error).message)
  }
}

async function setPrimary(photoId: number) {
  if (!material.value) return
  try {
    await api.setPrimaryPhoto(material.value.id, photoId)
    await load()
    ElMessage.success('已设为主图')
  } catch (e) {
    ElMessage.error((e as Error).message)
  }
}

async function deletePhoto(photoId: number) {
  if (!material.value) return
  try {
    await ElMessageBox.confirm('确认删除该照片？', '提示', {
      type: 'warning',
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      center: true,
    })
    await api.deletePhoto(material.value.id, photoId)
    await load()
    ElMessage.success('已删除')
  } catch (e) {
    if (e !== 'cancel') ElMessage.error((e as Error).message)
  }
}

onMounted(load)
</script>

<template>
  <div v-loading="loading" class="p-6 space-y-5">
    <!-- 顶部操作 -->
    <div class="flex items-center justify-between animate-fade-up">
      <div class="flex items-center gap-3">
        <el-button circle @click="router.push('/materials')" :icon="ArrowLeft" />
        <div>
          <div class="flex items-center gap-2 mb-0.5">
            <span class="code-tag">{{ material?.code }}</span>
            <span
              class="px-2 py-0.5 rounded text-[10px] font-mono uppercase"
              :style="{
                backgroundColor: stockStatus.color + '22',
                color: stockStatus.color,
                border: `1px solid ${stockStatus.color}44`,
              }"
            >
              {{ stockStatus.label }}
            </span>
          </div>
          <h1 class="font-display text-xl font-bold tracking-wide">
            {{ material?.name }}
          </h1>
        </div>
      </div>
      <div class="flex gap-2">
        <el-button @click="openEdit" :icon="Edit">编辑</el-button>
        <el-button type="danger" plain @click="handleDelete" :icon="Delete">删除</el-button>
      </div>
    </div>

    <div v-if="material" class="grid grid-cols-1 lg:grid-cols-3 gap-5">
      <!-- 照片画廊 -->
      <div class="lg:col-span-2 space-y-4">
        <div
          class="rounded-md border p-5 animate-fade-up"
          style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
        >
          <div class="flex items-center justify-between mb-4">
            <h2 class="font-display text-sm font-semibold uppercase tracking-wide">
              存量照片
              <span class="font-mono text-xs" style="color: var(--app-amber)">
                {{ material.photos.length }} 张
              </span>
            </h2>
            <span class="text-[10px] font-mono" style="color: var(--app-text-dim)">
              点击图片查看大图
            </span>
          </div>

          <div v-if="material.photos.length" class="grid grid-cols-2 md:grid-cols-3 gap-3">
            <div
              v-for="(photo, idx) in material.photos"
              :key="photo.id"
              class="relative group rounded overflow-hidden border cursor-pointer"
              style="border-color: var(--app-border-soft); aspect-ratio: 4/3"
              @click="openPreview(idx)"
            >
              <img :src="photo.url" class="w-full h-full object-cover transition-transform group-hover:scale-105" />
              <div
                v-if="photo.is_primary"
                class="absolute top-1.5 left-1.5 px-1.5 py-0.5 rounded text-[10px] font-mono uppercase font-semibold"
                style="background: var(--app-amber); color: #0a0d12"
              >
                主图
              </div>
              <div
                class="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center gap-1.5"
                style="background: rgba(10,13,18,0.85)"
                @click.stop
              >
                <el-button
                  size="small"
                  type="warning"
                  :icon="Star"
                  :disabled="photo.is_primary"
                  @click="setPrimary(photo.id)"
                >
                  主图
                </el-button>
                <el-button size="small" type="danger" :icon="Delete" @click="deletePhoto(photo.id)" />
              </div>
            </div>
          </div>
          <div v-else class="flex flex-col items-center justify-center py-16">
            <el-icon :size="48" style="color: var(--app-text-dim)"><Picture /></el-icon>
            <p class="mt-3 text-sm" style="color: var(--app-text-dim)">暂无照片</p>
            <el-button type="primary" class="mt-3" @click="openEdit" :icon="Edit">上传照片</el-button>
          </div>
        </div>
      </div>

      <!-- 信息面板 -->
      <div class="space-y-4">
        <div
          class="rounded-md border p-5 animate-fade-up"
          style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
        >
          <h2 class="font-display text-sm font-semibold uppercase tracking-wide mb-4 flex items-center gap-2">
            <el-icon :size="14" color="var(--app-amber)"><Box /></el-icon>
            备件信息
          </h2>
          <dl class="space-y-3 text-sm">
            <div class="flex justify-between gap-3">
              <dt style="color: var(--app-text-muted)">型号</dt>
              <dd class="font-mono text-right">{{ material.model || '—' }}</dd>
            </div>
            <div class="flex justify-between gap-3">
              <dt style="color: var(--app-text-muted)">分类</dt>
              <dd>
                <span v-if="material.category" class="px-2 py-0.5 rounded text-xs" style="background: var(--app-surface-2)">
                  {{ material.category }}
                </span>
                <span v-else style="color: var(--app-text-dim)">—</span>
              </dd>
            </div>
            <div class="flex justify-between gap-3">
              <dt style="color: var(--app-text-muted)">规格</dt>
              <dd class="font-mono text-right">{{ material.specification || '—' }}</dd>
            </div>
            <div class="h-px" style="background: var(--app-border-soft)"></div>
            <div class="flex justify-between items-center gap-3">
              <dt style="color: var(--app-text-muted)">库存</dt>
              <dd class="flex items-baseline gap-1">
                <span class="font-mono font-bold text-lg" :style="{ color: stockStatus.color }">
                  {{ material.stock_quantity }}
                </span>
                <span class="text-xs" style="color: var(--app-text-dim)">
                  / 阈值 {{ material.low_stock_threshold }}
                </span>
              </dd>
            </div>
            <div class="flex justify-between gap-3">
              <dt style="color: var(--app-text-muted)">存放位置</dt>
              <dd class="flex items-center gap-1 text-right">
                <el-icon :size="12" color="var(--app-amber)"><Location /></el-icon>
                <span>{{ material.location || '未指定' }}</span>
              </dd>
            </div>
          </dl>
        </div>

        <div
          v-if="material.remark"
          class="rounded-md border p-5 animate-fade-up"
          style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
        >
          <h2 class="font-display text-sm font-semibold uppercase tracking-wide mb-3">备注</h2>
          <p class="text-sm leading-relaxed" style="color: var(--app-text-muted)">
            {{ material.remark }}
          </p>
        </div>
      </div>
    </div>

    <!-- 图片预览 -->
    <el-image-viewer
      v-if="previewVisible"
      :url-list="previewList"
      :initial-index="previewIndex"
      @close="previewVisible = false"
      teleported
    />

    <!-- 编辑抽屉 -->
    <MaterialFormDrawer
      v-model="drawer.visible"
      :material="material"
      @saved="handleSaved"
    />
  </div>
</template>
