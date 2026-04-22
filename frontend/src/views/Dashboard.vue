<template>
  <div>
    <h2 style="margin-top: 0">总览看板</h2>

    <!-- 统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="知识总量" :value="stats.total_entries" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="最近7天新增" :value="stats.recent_entries" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="已发布" :value="stats.status_stats?.published || 0" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="待审核" :value="stats.status_stats?.draft || 0" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 分类统计 -->
      <el-col :span="12">
        <el-card>
          <template #header>分类分布</template>
          <el-table :data="stats.category_stats || []" stripe size="small">
            <el-table-column prop="category" label="分类" width="80" />
            <el-table-column prop="sub_category" label="子类" />
            <el-table-column prop="count" label="数量" width="80" />
          </el-table>
        </el-card>
      </el-col>

      <!-- 来源分布 -->
      <el-col :span="12">
        <el-card>
          <template #header>来源分布</template>
          <el-table :data="stats.source_stats || []" stripe size="small">
            <el-table-column prop="source_type" label="来源类型">
              <template #default="{ row }">
                <el-tag :type="row.source_type === 'auto_workflow' ? 'success' : 'primary'" size="small">
                  {{ row.source_type === 'auto_workflow' ? '自动沉淀' : '手动上传' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="count" label="数量" width="100" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { statsApi } from '../api'

const stats = ref({
  total_entries: 0,
  recent_entries: 0,
  category_stats: [],
  source_stats: [],
  status_stats: {},
})

onMounted(async () => {
  try {
    stats.value = await statsApi.getStats()
  } catch (e) {
    console.error('Failed to load stats', e)
  }
})
</script>
