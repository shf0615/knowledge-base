<template>
  <div>
    <h2 style="margin-top: 0">审核管理</h2>

    <el-table :data="items" stripe v-loading="loading">
      <el-table-column prop="title" label="标题" min-width="200" />
      <el-table-column prop="category" label="分类" width="80">
        <template #default="{ row }">
          <el-tag size="small">{{ row.category }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="source_agent" label="来源Agent" width="100" />
      <el-table-column prop="quality_score" label="质量评分" width="100">
        <template #default="{ row }">
          <el-text :type="(row.quality_score || 0) >= 80 ? 'success' : 'warning'">
            {{ row.quality_score ?? '-' }}
          </el-text>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="{ row }">
          {{ new Date(row.created_at).toLocaleString('zh-CN') }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button type="success" size="small" @click="doReview(row.id, 'approve')">通过</el-button>
          <el-button type="danger" size="small" @click="doReview(row.id, 'reject')">拒绝</el-button>
          <el-button type="info" size="small" @click="doReview(row.id, 'archive')">归档</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { knowledgeApi } from '../api'
import { ElMessage } from 'element-plus'

const items = ref([])
const loading = ref(false)

async function loadData() {
  loading.value = true
  try {
    const res = await knowledgeApi.list({ status: 'draft', page_size: 50 })
    items.value = res.items
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function doReview(id, action) {
  try {
    await knowledgeApi.review(id, { action })
    ElMessage.success('操作成功')
    loadData()
  } catch {
    ElMessage.error('操作失败')
  }
}

onMounted(loadData)
</script>
