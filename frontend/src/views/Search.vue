<template>
  <div>
    <h2 style="margin-top: 0">知识检索</h2>

    <!-- 搜索栏 -->
    <el-card style="margin-bottom: 20px">
      <el-form :inline="true" @submit.prevent="doSearch">
        <el-form-item style="flex: 1">
          <el-input
            v-model="query"
            placeholder="输入关键词搜索知识库..."
            prefix-icon="Search"
            size="large"
            clearable
            @keyup.enter="doSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-select v-model="category" placeholder="分类" clearable>
            <el-option label="需求" value="需求" />
            <el-option label="方案" value="方案" />
            <el-option label="开发" value="开发" />
            <el-option label="问题" value="问题" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="doSearch" :loading="loading" icon="Search">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 搜索结果 -->
    <div v-if="results.length > 0">
      <el-card v-for="item in results" :key="item.entry_id" style="margin-bottom: 12px; cursor: pointer" shadow="hover" @click="goDetail(item.entry_id)">
        <div style="display: flex; justify-content: space-between; align-items: flex-start">
          <div style="flex: 1">
            <h3 style="margin: 0 0 8px 0">{{ item.title }}</h3>
            <p style="color: #666; margin: 0 0 8px 0; font-size: 14px; line-height: 1.6">{{ item.content_snippet }}</p>
            <div style="display: flex; gap: 8px; flex-wrap: wrap">
              <el-tag size="small">{{ item.category }}</el-tag>
              <el-tag size="small" type="info" v-if="item.sub_category">{{ item.sub_category }}</el-tag>
              <el-tag size="small" type="success" v-if="item.source_type === 'auto_workflow'">自动沉淀</el-tag>
              <el-tag size="small" type="warning" v-for="tag in (item.tags || [])" :key="tag">{{ tag }}</el-tag>
            </div>
          </div>
          <div style="text-align: right; min-width: 60px">
            <el-text type="primary" size="large">{{ (item.score * 100).toFixed(0) }}%</el-text>
            <div style="font-size: 12px; color: #999">相关度</div>
          </div>
        </div>
      </el-card>
    </div>

    <el-empty v-else-if="searched && !loading" description="未找到相关知识" />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { searchApi } from '../api'

const router = useRouter()
const query = ref('')
const category = ref('')
const loading = ref(false)
const searched = ref(false)
const results = ref([])

async function doSearch() {
  if (!query.value.trim()) return
  loading.value = true
  searched.value = true
  try {
    const res = await searchApi.search({
      query: query.value,
      category: category.value || undefined,
      top_k: 10,
    })
    results.value = res.results || []
  } catch (e) {
    console.error(e)
    results.value = []
  } finally {
    loading.value = false
  }
}

function goDetail(id) {
  router.push(`/knowledge/${id}`)
}
</script>
