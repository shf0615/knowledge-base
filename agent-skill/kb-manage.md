---
name: kb-manage
description: 知识库管理 — 搜索、创建、更新知识条目
---

# 知识库管理 Skill

通过知识库后端 API 完成知识的搜索、创建和更新操作。

## 后端地址

- API 地址：`http://localhost:8000`
- 账号：`admin` / `admin123`

## 认证

所有操作前需先获取 token：

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' | jq -r '.access_token')
```

## 操作一：搜索知识

从知识库中检索相关内容，支持语义搜索和关键词混合检索。

```bash
curl -s -X POST http://localhost:8000/api/v1/search/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "搜索关键词",
    "category": "可选：需求/方案/开发/问题",
    "top_k": 5,
    "search_mode": "hybrid"
  }'
```

参数说明：
- `query`（必填）：搜索关键词或问题描述
- `category`（可选）：按分类过滤，可选值为 `需求`、`方案`、`开发`、`问题`
- `sub_category`（可选）：子分类
- `project_id`（可选）：按项目 ID 过滤
- `top_k`（可选）：返回结果数量，默认 5

## 操作二：创建知识

将新的知识条目保存到知识库。

```bash
curl -s -X POST http://localhost:8000/api/v1/knowledge/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "知识标题",
    "content": "知识内容，支持 Markdown 格式",
    "category": "需求/方案/开发/问题",
    "sub_category": "子分类",
    "tags": ["标签1", "标签2"],
    "priority": 0,
    "source_type": "agent"
  }'
```

参数说明：
- `title`（必填）：知识标题
- `content`（必填）：知识正文，支持 Markdown
- `category`（必填）：分类，可选值为 `需求`、`方案`、`开发`、`问题`
- `sub_category`（可选）：子分类
- `tags`（可选）：标签列表
- `priority`（可选）：优先级 0-5，默认 0
- `source_type`（可选）：来源类型，agent 调用时填 `agent`
- `source_agent`（可选）：来源 agent 名称
- `workflow_stage`（可选）：工作流阶段

## 操作三：更新知识

更新已有的知识条目，只需传入要修改的字段。

```bash
curl -s -X PUT http://localhost:8000/api/v1/knowledge/{entry_id} \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "新标题",
    "content": "新内容",
    "category": "新分类",
    "tags": ["新标签"],
    "status": "published"
  }'
```

参数说明：
- `entry_id`（必填）：URL 路径中的知识条目 ID
- `title`（可选）：新标题
- `content`（可选）：新内容
- `category`（可选）：新分类
- `sub_category`（可选）：新子分类
- `tags`（可选）：新标签列表
- `priority`（可选）：新优先级
- `status`（可选）：新状态，可选 `draft`、`published`、`archived`

## 使用流程

1. **搜索知识**：当需要查找已有知识时，使用操作一进行检索
2. **创建知识**：当需要沉淀新知识时，使用操作二创建条目，确保提供标题、内容和分类
3. **更新知识**：当需要修改已有条目时，先搜索获取条目 ID，再使用操作三更新

## 注意事项

- token 有效期 24 小时，过期后重新获取
- 创建知识时 `category` 必须为 `需求`、`方案`、`开发`、`问题` 之一
- 更新知识时至少提供一个要修改的字段
- 搜索结果按相关性排序，包含标题、内容摘要、分类等信息
