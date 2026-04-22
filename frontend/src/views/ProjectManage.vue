<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2 style="margin: 0">项目管理</h2>
      <el-button type="primary" icon="Plus" @click="showCreateDialog = true">新建项目</el-button>
    </div>

    <el-table :data="projects" stripe v-loading="loading">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="项目名称" width="150" />
      <el-table-column prop="description" label="描述" min-width="200" />
    </el-table>

    <!-- 新建对话框 -->
    <el-dialog v-model="showCreateDialog" title="新建项目" width="400">
      <el-form :model="newProject" label-width="60px">
        <el-form-item label="名称">
          <el-input v-model="newProject.name" placeholder="项目名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newProject.description" type="textarea" placeholder="项目描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createProject">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { projectApi } from '../api'
import { ElMessage } from 'element-plus'

const projects = ref([])
const loading = ref(false)
const showCreateDialog = ref(false)
const newProject = ref({ name: '', description: '' })

async function loadData() {
  loading.value = true
  try {
    projects.value = await projectApi.list()
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function createProject() {
  if (!newProject.value.name) {
    ElMessage.warning('请输入项目名称')
    return
  }
  try {
    await projectApi.create(newProject.value)
    ElMessage.success('创建成功')
    showCreateDialog.value = false
    newProject.value = { name: '', description: '' }
    loadData()
  } catch {
    ElMessage.error('创建失败')
  }
}

onMounted(loadData)
</script>
