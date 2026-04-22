<template>
  <div>
    <h2 style="margin-top: 0">用户管理</h2>

    <el-table :data="users" stripe v-loading="loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" width="120" />
      <el-table-column prop="display_name" label="显示名" width="120" />
      <el-table-column prop="email" label="邮箱" min-width="180" />
      <el-table-column prop="department" label="部门" width="100" />
      <el-table-column prop="role" label="角色" width="120">
        <template #default="{ row }">
          <el-select v-model="row.role" size="small" @change="updateUser(row)">
            <el-option label="超级管理员" value="superadmin" />
            <el-option label="项目管理员" value="project_admin" />
            <el-option label="普通用户" value="user" />
            <el-option label="只读用户" value="readonly" />
          </el-select>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-switch v-model="row.is_active" @change="updateUser(row)" />
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { userApi } from '../api'
import { ElMessage } from 'element-plus'

const users = ref([])
const loading = ref(false)

async function loadData() {
  loading.value = true
  try {
    users.value = await userApi.list()
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function updateUser(user) {
  try {
    await userApi.update(user.id, { role: user.role, is_active: user.is_active })
    ElMessage.success('更新成功')
  } catch {
    ElMessage.error('更新失败')
    loadData()
  }
}

onMounted(loadData)
</script>
