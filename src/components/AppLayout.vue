<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  Odometer,
  Box,
  Search,
  Cpu,
  Menu as MenuIcon,
  RefreshRight,
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const navItems = [
  { name: 'dashboard', path: '/', label: '仪表盘', icon: Odometer },
  { name: 'materials', path: '/materials', label: '备件库管理', icon: Box },
  { name: 'compare', path: '/compare', label: '物料比对识别', icon: Search },
]

const activeName = computed(() => {
  if (route.path === '/') return 'dashboard'
  if (route.path.startsWith('/materials')) return 'materials'
  if (route.path.startsWith('/compare')) return 'compare'
  return ''
})

const pageTitle = computed(() => (route.meta.title as string) || '仓库物料比对识别系统')

const collapsed = ref(false)

const now = ref(new Date())
let timer: number
onMounted(() => {
  timer = window.setInterval(() => {
    now.value = new Date()
  }, 1000)
})
onUnmounted(() => clearInterval(timer))

const clock = computed(() => {
  const d = now.value
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
})

const dateText = computed(() => {
  const d = now.value
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
})
</script>

<template>
  <div class="flex h-screen w-full overflow-hidden">
    <!-- 侧边栏 -->
    <aside
      class="flex flex-col border-r transition-all duration-300"
      :class="[
        collapsed ? 'w-16' : 'w-60',
      ]"
      style="background-color: var(--app-surface); border-color: var(--app-border-soft)"
    >
      <!-- Logo -->
      <div
        class="flex items-center gap-3 px-4 h-16 border-b shrink-0"
        style="border-color: var(--app-border-soft)"
      >
        <div
          class="w-9 h-9 rounded flex items-center justify-center shrink-0"
          style="background: linear-gradient(135deg, var(--app-amber), #d97706)"
        >
          <el-icon :size="20" color="#0a0d12"><Cpu /></el-icon>
        </div>
        <div v-show="!collapsed" class="overflow-hidden">
          <div class="font-display font-bold text-[15px] leading-tight tracking-wide">
            MATERIAL<span style="color: var(--app-amber)">·</span>SCAN
          </div>
          <div class="text-[10px] uppercase tracking-[0.2em]" style="color: var(--app-text-dim)">
            仓库物料比对系统
          </div>
        </div>
      </div>

      <!-- 导航 -->
      <nav class="flex-1 py-4 px-2 space-y-1">
        <button
          v-for="item in navItems"
          :key="item.name"
          @click="router.push(item.path)"
          class="group w-full flex items-center gap-3 px-3 py-2.5 rounded text-sm transition-all relative"
          :class="[
            activeName === item.name
              ? 'text-[var(--app-amber)]'
              : 'text-[var(--app-text-muted)] hover:text-[var(--app-text)]',
          ]"
          :style="
            activeName === item.name
              ? 'background: rgba(245,158,11,0.08); box-shadow: inset 2px 0 0 var(--app-amber)'
              : ''
          "
        >
          <el-icon :size="18" class="shrink-0">
            <component :is="item.icon" />
          </el-icon>
          <span v-show="!collapsed" class="font-medium">{{ item.label }}</span>
        </button>
      </nav>

      <!-- 折叠按钮 -->
      <div
        class="p-2 border-t shrink-0"
        style="border-color: var(--app-border-soft)"
      >
        <button
          @click="collapsed = !collapsed"
          class="w-full flex items-center justify-center gap-2 py-2 rounded text-xs transition-colors"
          style="color: var(--app-text-dim)"
        >
          <el-icon :size="14"><MenuIcon /></el-icon>
          <span v-show="!collapsed">收起</span>
        </button>
      </div>
    </aside>

    <!-- 主区域 -->
    <div class="flex-1 flex flex-col overflow-hidden">
      <!-- 顶栏 -->
      <header
        class="h-16 shrink-0 flex items-center justify-between px-6 border-b"
        style="background-color: rgba(19,24,32,0.7); border-color: var(--app-border-soft); backdrop-filter: blur(8px)"
      >
        <div class="flex items-center gap-3">
          <div class="flex items-center gap-2">
            <span class="w-2 h-2 rounded-full animate-pulse-slow" style="background-color: var(--app-green)"></span>
            <span class="text-[10px] uppercase tracking-[0.2em]" style="color: var(--app-text-dim)">
              SYSTEM ONLINE
            </span>
          </div>
          <span class="text-[var(--app-border)]">|</span>
          <h1 class="font-display font-semibold text-base tracking-wide">{{ pageTitle }}</h1>
        </div>

        <div class="flex items-center gap-5">
          <div class="hidden md:flex items-center gap-4 text-[11px]" style="color: var(--app-text-muted)">
            <div class="flex items-center gap-1.5">
              <el-icon :size="13"><RefreshRight /></el-icon>
              <span class="font-mono">{{ dateText }}</span>
            </div>
          </div>
          <div
            class="px-3 py-1.5 rounded font-mono text-sm tracking-wider"
            style="background: rgba(245,158,11,0.08); color: var(--app-amber); border: 1px solid rgba(245,158,11,0.2)"
          >
            {{ clock }}
          </div>
        </div>
      </header>

      <!-- 内容区 -->
      <main class="flex-1 overflow-auto">
        <router-view />
      </main>
    </div>
  </div>
</template>
