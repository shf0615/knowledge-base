import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
  },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
      { path: 'search', name: 'Search', component: () => import('../views/Search.vue') },
      { path: 'upload', name: 'Upload', component: () => import('../views/Upload.vue') },
      { path: 'knowledge', name: 'KnowledgeList', component: () => import('../views/KnowledgeList.vue') },
      { path: 'knowledge/:id', name: 'KnowledgeDetail', component: () => import('../views/KnowledgeDetail.vue') },
      { path: 'review', name: 'Review', component: () => import('../views/Review.vue') },
      { path: 'users', name: 'UserManage', component: () => import('../views/UserManage.vue') },
      { path: 'projects', name: 'ProjectManage', component: () => import('../views/ProjectManage.vue') },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.path !== '/login' && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
