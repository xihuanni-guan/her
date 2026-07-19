import { createRouter, createWebHistory } from 'vue-router'
import AppLayout from '@/components/AppLayout.vue'
import DashboardPage from '@/pages/DashboardPage.vue'
import MaterialsPage from '@/pages/MaterialsPage.vue'
import MaterialDetailPage from '@/pages/MaterialDetailPage.vue'
import ComparePage from '@/pages/ComparePage.vue'

const routes = [
  {
    path: '/',
    component: AppLayout,
    children: [
      {
        path: '',
        name: 'dashboard',
        component: DashboardPage,
        meta: { title: '仪表盘', icon: 'Odometer' },
      },
      {
        path: 'materials',
        name: 'materials',
        component: MaterialsPage,
        meta: { title: '备件库管理', icon: 'Box' },
      },
      {
        path: 'materials/:id',
        name: 'material-detail',
        component: MaterialDetailPage,
        meta: { title: '备件详情', hidden: true },
      },
      {
        path: 'compare',
        name: 'compare',
        component: ComparePage,
        meta: { title: '物料比对识别', icon: 'Search' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
