<script setup lang="ts">
import { ref, onMounted, reactive, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '@/lib/api'
import type { PaginatedMaterials, Material } from '@/types'
import MaterialCard from '@/components/MaterialCard.vue'
import MaterialFormDrawer from '@/components/MaterialFormDrawer.vue'
import { Search, Plus, Refresh } from '@element-plus/icons-vue'

const data = ref<PaginatedMaterials>({ items: [], total: 0, page: 1, page_size: 12 })
const loading = ref(true)
const categories = ref<string[]>([])

const filters = reactive({
  search: '',
  category: '',
  lowStock: false,
})

const pagination = reactive({ page: 1, pageSize: 12 })

const drawer = reactive({
  visible: false,
  material: null as Material | null,
})

async function load() {
  loading.value = true
  try {
    data.value = await api.listMaterials({
      search: filters.search || undefined,
      category: filters.category || undefined,
      low_stock: filters.lowStock || undefined,
      page: pagination.page,
      page_size: pagination.pageSize,
    })
  } catch (e) {
    ElMessage.error((e as Error).message)
  } finally {
    loading.value = false
  }
}

async function loadCategories() {
  try {
    categories.value = await api.listCategories()
  } catch {
    // ignore
  }
}

function openCreate() {
  drawer.material = null
  drawer.visible = true
}

function openEdit(material: Material) {
  drawer.material = material
  drawer.visible = true
}

function handleSaved() {
  load()
  loadCategories()
}

async function handleDelete(id: number, code: string) {
  try {
    await ElMessageBox.confirm(
      `确认删除备件 ${code}？关联的照片与特征将一并删除。`,
      '删除确认',
      {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        center: true,
      },
    )
    await api.deleteMaterial(id)
    ElMessage.success('已删除')
    load()
    loadCategories()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error((e as Error).message)
  }
}

let searchTimer: number
watch(() => filters.search, () => {
  clearTimeout(searchTimer)
  searchTimer = window.setTimeout(() => {
    pagination.page = 1
    load()
  }, 300)
})

watch(() => filters.category, () => {
  pagination.page = 1
  load()
})

watch(() => filters.lowStock, () => {
  pagination.page = 1
  load()
})

function handlePageChange(p: number) {
  pagination.page = p
  load()
}

onMounted(() => {
  load()
  loadCategories()
})
</script>

<template>
  <div class="p-6 space-y-5">
    <!-- 标题 -->
    <div class="flex items-end justify-between animate-fade-up">
      <div>
        <h1 class="font-display text-2xl font-bold tracking-wide mb-1">
          备件库管理
          <span class="font-mono text-sm font-normal" style="color: var(--app-amber)">/ MATERIALS</span>
        </h1>
        <p class="text-xs" style="color: var(--app-text-muted)">
          共 {{ data.total }} 个备件 · 维护备件信息与存量照片
        </p>
      </div>
      <el-button type="primary" @click="openCreate" :icon="Plus">新增备件</el-button>
    </div>

    <!-- 筛选栏 -->
    <div
      class="rounded-md border p-3 flex flex-wrap items-center gap-3 animate-fade-up"
      style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
    >
      <el-input
        v-model="filters.search"
        placeholder="搜索编号 / 名称 / 型号 / 规格"
        :prefix-icon="Search"
        clearable
        class="!w-72"
      />
      <el-select
        v-model="filters.category"
        placeholder="全部分类"
        clearable
        class="!w-44"
      >
        <el-option
          v-for="cat in categories"
          :key="cat"
          :label="cat"
          :value="cat"
        />
      </el-select>
      <el-checkbox v-model="filters.lowStock">仅看低库存</el-checkbox>
      <div class="flex-1"></div>
      <el-button @click="load" :icon="Refresh" circle plain size="small" />
    </div>

    <!-- 卡片网格 -->
    <div v-loading="loading" class="min-h-[300px]">
      <div v-if="data.items.length" class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4 stagger">
        <MaterialCard
          v-for="m in data.items"
          :key="m.id"
          :material="m"
        />
      </div>
      <div
        v-else-if="!loading"
        class="flex flex-col items-center justify-center py-20"
      >
        <el-icon :size="48" style="color: var(--app-text-dim)"><Search /></el-icon>
        <p class="mt-4 text-sm" style="color: var(--app-text-muted)">未找到匹配的备件</p>
        <el-button type="primary" class="mt-3" @click="openCreate" :icon="Plus">
          新增第一个备件
        </el-button>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="data.total > 0" class="flex justify-center pt-2">
      <el-pagination
        :current-page="pagination.page"
        :page-size="pagination.pageSize"
        :total="data.total"
        layout="prev, pager, next, total"
        @current-change="handlePageChange"
        background
      />
    </div>

    <!-- 抽屉 -->
    <MaterialFormDrawer
      v-model="drawer.visible"
      :material="drawer.material"
      @saved="handleSaved"
    />
  </div>
</template>
