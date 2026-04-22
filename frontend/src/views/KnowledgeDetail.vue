<template>
  <div v-loading="loading">
    <el-page-header @back="$router.back()" style="margin-bottom: 20px">
      <template #content>{{ entry?.title || '知识详情' }}</template>
      <template #extra>
        <el-button type="primary" @click="startEdit" :disabled="!entry" v-if="!editing">编辑</el-button>
        <el-button type="success" @click="saveEdit" v-if="editing">保存</el-button>
        <el-button @click="cancelEdit" v-if="editing">取消</el-button>
        <el-button type="danger" @click="handleDelete" :disabled="!entry">删除</el-button>
      </template>
    </el-page-header>

    <el-card v-if="entry && !editing">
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

    <!-- 编辑表单 -->
    <el-card v-if="entry && editing">
      <el-form :model="form" label-width="80px">
        <el-form-item label="标题">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="分类">
              <el-select v-model="form.category" style="width: 100%">
                <el-option label="需求" value="需求" />
                <el-option label="方案" value="方案" />
                <el-option label="开发" value="开发" />
                <el-option label="问题" value="问题" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="子分类">
              <el-input v-model="form.sub_category" placeholder="可选" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="优先级">
              <el-input-number v-model="form.priority" :min="0" :max="5" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="状态">
          <el-select v-model="form.status" style="width: 200px">
            <el-option label="草稿" value="draft" />
            <el-option label="已发布" value="published" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-form-item>
        <el-form-item label="标签">
          <div style="display: flex; gap: 8px; flex-wrap: wrap; align-items: center">
            <el-tag v-for="(tag, i) in form.tags" :key="i" closable @close="form.tags.splice(i, 1)">{{ tag }}</el-tag>
            <el-input
              v-if="showTagInput"
              ref="tagInputRef"
              v-model="newTag"
              size="small"
              style="width: 100px"
              @keyup.enter="addTag"
              @blur="addTag"
            />
            <el-button v-else size="small" @click="showTagInput = true">+ 标签</el-button>
          </div>
        </el-form-item>
        <el-form-item label="内容">
          <el-input v-model="form.content" type="textarea" :rows="15" />
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { knowledgeApi } from '../api'
import { ElMessageBox, ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const entry = ref(null)
const loading = ref(true)
const editing = ref(false)
const form = ref({})
const showTagInput = ref(false)
const newTag = ref('')
const tagInputRef = ref(null)

onMounted(async () => {
  try {
    entry.value = await knowledgeApi.get(route.params.id)
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})

function startEdit() {
  form.value = {
    title: entry.value.title,
    content: entry.value.content,
    category: entry.value.category,
    sub_category: entry.value.sub_category || '',
    priority: entry.value.priority,
    tags: [...(entry.value.tags || [])],
    status: entry.value.status,
  }
  editing.value = true
}

function cancelEdit() {
  editing.value = false
}

async function saveEdit() {
  if (!form.value.title) {
    ElMessage.warning('标题不能为空')
    return
  }
  try {
    entry.value = await knowledgeApi.update(entry.value.id, form.value)
    ElMessage.success('保存成功')
    editing.value = false
  } catch (e) {
    ElMessage.error('保存失败')
    console.error(e)
  }
}

function addTag() {
  const tag = newTag.value.trim()
  if (tag && !form.value.tags.includes(tag)) {
    form.value.tags.push(tag)
  }
  newTag.value = ''
  showTagInput.value = false
}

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
