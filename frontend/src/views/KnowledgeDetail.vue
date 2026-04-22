<template>
  <div v-loading="loading">
    <el-page-header @back="$router.back()" style="margin-bottom: 20px">
      <template #content>{{ entry?.title || '知识详情' }}</template>
      <template #extra>
        <el-button type="danger" @click="handleDelete" :disabled="!entry">删除</el-button>
      </template>
    </el-page-header>

    <el-card v-if="entry">
      <!-- 元信息 -->
      <div style="display: flex; gap: 8px; margin-bottom: 16px; flex-wrap: wrap">
        <el-tag>{{ entry.category }}</el-tag>
        <el-tag type="info" v-if="entry.sub_category">{{ entry.sub_category }}</el-tag>
        <el-tag type="danger" v-if="entry.priority >= 3">高优先级 ③</el-tag>
        <el-tag :type="entry.source_type === 'auto_workflow' ? 'success' : 'primary'">
          {{ entry.source_type === 'auto_workflow' ? '自动沉淀' : '手动上传' }}
        </el-tag>
        <el-tag type="warning" v-if="entry.source_agent">{{ entry.source_agent }}</el-tag>
        <el-tag type="info" v-for="tag in (entry.tags || [])" :key="tag">{{ tag }}</el-tag>
      </div>

      <!-- 统计 -->
      <el-descriptions :column="4" size="small" border style="margin-bottom: 16px">
        <el-descriptions-item label="状态">
          <el-tag :type="entry.status === 'published' ? 'success' : 'info'" size="small">{{ entry.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="查看次数">{{ entry.view_count }}</el-descriptions-item>
        <el-descriptions-item label="使用次数">{{ entry.use_count }}</el-descriptions-item>
        <el-descriptions-item label="质量评分">{{ entry.quality_score ?? '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ new Date(entry.created_at).toLocaleString('zh-CN') }}</el-descriptions-item>
        <el-descriptions-item label="更新时间">{{ new Date(entry.updated_at).toLocaleString('zh-CN') }}</el-descriptions-item>
      </el-descriptions>

      <!-- 内容 -->
      <el-divider>内容</el-divider>
      <div class="content-area" v-html="renderContent(entry.content)"></div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { knowledgeApi } from '../api'
import { ElMessageBox, ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const entry = ref(null)
const loading = ref(true)

onMounted(async () => {
  try {
    entry.value = await knowledgeApi.get(route.params.id)
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})

async function handleDelete() {
  try {
    await ElMessageBox.confirm(`确定删除「${entry.value.title}」？此操作不可恢复。`, '确认删除', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await knowledgeApi.delete(entry.value.id)
    ElMessage.success('删除成功')
    router.back()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

function renderContent(text) {
  if (!text) return ''
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br/>')
}
</script>

<style scoped>
.content-area {
  line-height: 1.8;
  font-size: 14px;
  color: #333;
  white-space: pre-wrap;
  word-break: break-word;
}
</style>
