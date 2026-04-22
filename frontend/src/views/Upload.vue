<template>
  <div>
    <h2 style="margin-top: 0">上传知识</h2>

    <el-card>
      <el-upload
        drag
        action=""
        :auto-upload="false"
        :on-change="handleFileChange"
        :file-list="fileList"
        :limit="1"
        accept=".pdf,.docx,.doc,.md,.txt,.c,.h,.cpp,.py,.xlsx,.pptx"
      >
        <el-icon class="el-icon--upload" :size="48"><UploadFilled /></el-icon>
        <div class="el-upload__text">拖拽文件到此处，或 <em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">支持 PDF、Word、Markdown、代码文件、Excel、PPT，最大 100MB</div>
        </template>
      </el-upload>

      <!-- 分类信息 -->
      <el-divider v-if="selectedFile" />
      <el-form v-if="selectedFile" :model="form" label-width="80px" style="max-width: 600px; margin-top: 20px">
        <el-form-item label="分类">
          <el-select v-model="form.category" placeholder="选择分类（或由AI自动判断）" clearable>
            <el-option label="需求" value="需求" />
            <el-option label="方案" value="方案" />
            <el-option label="开发" value="开发" />
            <el-option label="问题" value="问题" />
          </el-select>
        </el-form-item>
        <el-form-item label="子类">
          <el-input v-model="form.sub_category" placeholder="如：架构、硬件、组件、应用..." />
        </el-form-item>
        <el-form-item label="项目">
          <el-select v-model="form.project_id" placeholder="选择项目" clearable>
            <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="优先级">
          <el-radio-group v-model="form.priority">
            <el-radio :value="0">普通</el-radio>
            <el-radio :value="3">高优先级 ③</el-radio>
          </el-radio-group>
        </el-form-item>

        <!-- AI 分类建议 -->
        <el-alert v-if="aiSuggestion" type="info" :closable="false" style="margin-bottom: 16px">
          <template #title>
            AI 分类建议：{{ aiSuggestion.category }} > {{ aiSuggestion.sub_category }}
            （置信度 {{ ((aiSuggestion.confidence || 0) * 100).toFixed(0) }}%）
          </template>
          <el-button size="small" type="primary" link @click="applySuggestion">采用建议</el-button>
        </el-alert>

        <el-form-item>
          <el-button type="primary" @click="doUpload" :loading="uploading">上传并入库</el-button>
          <el-button @click="previewClassify" :loading="classifying">AI 预分类</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { uploadApi, projectApi } from '../api'
import { ElMessage } from 'element-plus'

const fileList = ref([])
const selectedFile = ref(null)
const projects = ref([])
const aiSuggestion = ref(null)
const uploading = ref(false)
const classifying = ref(false)

const form = ref({
  category: '',
  sub_category: '',
  project_id: null,
  priority: 0,
})

onMounted(async () => {
  try {
    projects.value = await projectApi.list()
  } catch {}
})

function handleFileChange(file) {
  selectedFile.value = file.raw
  aiSuggestion.value = null
}

async function previewClassify() {
  if (!selectedFile.value) return
  classifying.value = true
  try {
    const fd = new FormData()
    fd.append('file', selectedFile.value)
    aiSuggestion.value = await uploadApi.classifyPreview(fd)
  } catch {
    ElMessage.error('AI 分类预览失败')
  } finally {
    classifying.value = false
  }
}

function applySuggestion() {
  if (aiSuggestion.value) {
    form.value.category = aiSuggestion.value.category || ''
    form.value.sub_category = aiSuggestion.value.sub_category || ''
    form.value.priority = aiSuggestion.value.priority || 0
  }
}

async function doUpload() {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  uploading.value = true
  try {
    const fd = new FormData()
    fd.append('file', selectedFile.value)
    if (form.value.category) fd.append('category', form.value.category)
    if (form.value.sub_category) fd.append('sub_category', form.value.sub_category)
    if (form.value.project_id) fd.append('project_id', form.value.project_id)
    fd.append('priority', form.value.priority)

    await uploadApi.uploadFile(fd)
    ElMessage.success('上传成功，已自动解析入库')
    // 重置
    fileList.value = []
    selectedFile.value = null
    aiSuggestion.value = null
    form.value = { category: '', sub_category: '', project_id: null, priority: 0 }
  } catch {
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}
</script>
