<template>
  <div>
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px">
      <h2 style="margin: 0">知识浏览</h2>
    </div>

    <!-- 过滤器 -->
    <el-card style="margin-bottom: 16px">
      <el-form :inline="true">
        <el-form-item label="分类">
          <el-select v-model="filters.category" placeholder="全部" clearable @change="loadData">
            <el-option label="需求" value="需求" />
            <el-option label="方案" value="方案" />
            <el-option label="开发" value="开发" />
            <el-option label="问题" value="问题" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable @change="loadData">
            <el-option label="已发布" value="published" />
            <el-option label="草稿" value="draft" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 列表 -->
    <el-table :data="items" stripe @row-click="goDetail" style="cursor: pointer" v-loading="loading">
      <el-table-column prop="title" label="标题" min-width="200" />
      <el-table-column prop="category" label="分类" width="80">
        <template #default="{ row }">
          <el-tag size="small">{{ row.category }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="sub_category" label="子类" width="100" />
      <el-table-column prop="source_type" label="来源" width="100">
        <template #default="{ row }">
          <el-tag :type="row.source_type === 'auto_workflow' ? 'success' : 'primary'" size="small">
            {{ row.source_type === 'auto_workflow' ? '自动' : '手动' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="priority" label="优先级" width="80">
        <template #default="{ row }">
          <el-tag v-if="row.priority >= 3" type="danger" size="small">③</el-tag>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="view_count" label="查看" width="60" />
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="{ row }">
          {{ new Date(row.created_at).toLocaleString('zh-CN') }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="80" align="center">
        <template #default="{ row }">
          <el-button type="danger" link size="small" @click.stop="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div style="margin-top: 16px; display: flex; justify-content: center">
      <el-pagination
        v-model:current-page="page"
        :page-size="20"
        :total="total"
        layout="prev, pager, next, total"
        @current-change="loadData"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { knowledgeApi } from '../api'
import { ElMessageBox, ElMessage } from 'element-plus'

const router = useRouter()
const items = ref([])
const loading = ref(false)
const page = ref(1)
const total = ref(0)
const filters = ref({ category: '', status: '' })

async function loadData() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: 20 }
    if (filters.value.category) params.category = filters.value.category
    if (filters.value.status) params.status = filters.value.status
    const res = await knowledgeApi.list(params)
    items.value = res.items
    total.value = res.total
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function goDetail(row) {
  router.push(`/knowledge/${row.id}`)
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确定删除「${row.title}」？此操作不可恢复。`, '确认删除', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await knowledgeApi.delete(row.id)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

onMounted(loadData)
</script>
