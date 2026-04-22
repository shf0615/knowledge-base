# 企业级 AI 知识库 — 用户使用手册

**版本**: 1.0  
**最后更新**: 2026年4月22日  
**系统**: Knowledge Base v1.0

---

## 目录

1. [系统概述](#系统概述)
2. [快速开始](#快速开始)
3. [前端功能指南](#前端功能指南)
4. [后端API文档](#后端api文档)
5. [Docker部署与管理](#docker部署与管理)
6. [系统架构与配置](#系统架构与配置)
7. [Agent集成指南](#agent集成指南)
8. [故障排查](#故障排查)

---

## 系统概述

### 1.1 系统定位

企业级 AI 知识库系统是一套**私有化部署的知识管理平台**，为公司（10-50人）构建统一的知识底座。系统支持：

- **双路径写入**：工作流自动沉淀 + 用户手动上传
- **精准检索**：混合检索（向量语义 + 关键词精确）+ 重排序
- **权限隔离**：项目级权限控制，不同部门/项目看不同内容
- **私有化安全**：全部内网部署，数据不出公司网络

### 1.2 核心功能

| 功能 | 说明 |
|------|------|
| **知识检索** | 通过关键词或语义检索相关知识，支持分类和项目过滤 |
| **文件上传** | 上传 PDF/Word/代码等文档，自动解析、分块、向量化入库 |
| **知识浏览** | 按分类浏览知识树，查看知识详情和原始文件 |
| **AI分类建议** | 上传文件时，AI自动建议最佳分类和标签 |
| **知识审核** | 管理员审核低质量知识条目，确保知识库质量 |
| **统计看板** | 实时展示知识库统计数据：分类分布、来源分布、新增趋势 |
| **用户管理** | 超级管理员管理用户、角色、项目权限 |
| **项目管理** | 创建项目，隔离不同部门/项目的知识 |

### 1.3 知识分类体系

知识库采用四层分类体系：

```
知识库
├── 需求（系统需求、测试需求、客户需求）
├── 方案（按项目划分：流媒体、数字钥匙等）
├── 开发（架构、硬件、组件、应用）
└── 问题（按组件划分：架构问题、硬件问题、组件问题、应用问题）
```

---

## 快速开始

### 2.1 访问系统

系统部署在公司内网，通过以下地址访问：

```
Web界面:    http://<服务器IP>/
API文档:    http://<服务器IP>/docs
Agent接口:  http://<服务器IP>/tools/ 或 http://<服务器IP>/mcp/
```

### 2.2 登录

1. 打开Web界面，进入登录页
2. 输入用户名和密码，点击"登录"
3. 首次使用请联系管理员获取账号

**默认管理员**（首次部署）：
- 用户名：`admin`
- 密码：`admin123`
- 建议部署后立即修改密码

### 2.3 用户角色

| 角色 | 权限 | 适用场景 |
|------|------|----------|
| **超级管理员** | 全部权限：管理用户、项目、系统配置、审核知识 | 系统管理员 |
| **项目管理员** | 管理所属项目的知识、审核、成员权限 | 项目主管 |
| **普通用户** | 上传/检索所属项目的知识 | 普通员工 |
| **只读用户** | 仅检索所属项目的知识，不可上传/删除 | 临时查阅权限 |
| **Agent服务账号** | 通过API读写知识，按项目隔离 | AI Agent集成 |

---

## 前端功能指南

### 3.1 仪表板（Dashboard）

首页展示知识库统计概览：

- **知识总量**：知识库中已发布的条目总数
- **最近7天新增**：过去一周新添加的知识数
- **已发布/待审核**：按发布状态统计
- **分类分布表**：各分类的知识数量统计
- **来源分布表**：自动沉淀 vs 手动上传的比例

![Dashboard](demo-dashboard.png)

**使用场景**：
- 快速了解知识库整体状态
- 监控知识更新频率
- 发现知识覆盖缺口

### 3.2 知识检索（Search）

执行知识搜索并查看结果：

#### 操作步骤

1. **输入关键词**
   - 在搜索框输入要查找的内容
   - 支持中文、英文、特殊字符
   - 按 Enter 或点击"搜索"按钮

2. **筛选条件**
   - **分类**：按知识分类筛选（需求/方案/开发/问题）
   - **项目**：按项目筛选（仅超管可见全部项目）

3. **查看结果**
   - 每个结果卡片显示：
     - **标题**
     - **内容摘要**
     - **标签**：知识相关标签
     - **相关度**：与查询的匹配程度（0-100%）
     - **来源**：自动沉淀或手动上传
   - 点击卡片查看详细信息

#### 检索模式

系统支持三种检索模式（自动选择最优）：

- **语义检索**：理解查询含义，适合描述性问题
  - 例：`数字钥匙的安全认证有哪些方案`
- **关键词检索**：精确匹配关键词，适合查找特定值
  - 例：`KW45 LPSPI 寄存器 0x4002F000`
- **混合检索**：结合语义和关键词，默认使用

![Search](demo-search.png)

### 3.3 文件上传（Upload）

上传文档到知识库：

#### 支持的文件格式

| 格式 | 说明 | 最大大小 |
|------|------|----------|
| PDF | 包含文字和扫描PDF | 100MB |
| Word (.docx) | 保留标题层级结构 | 100MB |
| Markdown (.md) | 按标题分块 | 100MB |
| 代码文件 | .c/.h/.cpp/.py/.java/.go等 | 100MB |
| Excel (.xlsx) | 按行/Sheet转为文本 | 100MB |
| PPT (.pptx) | 按页提取文本 | 100MB |
| 纯文本 (.txt) | UTF-8编码 | 100MB |

#### 上传步骤

1. **选择文件**
   - 拖拽文件到上传框，或点击选择文件
   - 一次只能上传一个文件

2. **设置分类**
   - **分类**：选择 需求/方案/开发/问题
   - **子类**：输入更具体的分类（如：架构、硬件、组件）
   - **项目**：选择该知识所属的项目
   - **优先级**：普通 (0) 或 高优先级 ③

3. **获取AI分类建议**（可选）
   - 点击"AI 预分类"按钮
   - 系统会分析文件内容，给出分类建议和置信度
   - 建议显示在黄色提示框中
   - 可点击"采用建议"一键应用

4. **上传**
   - 点击"上传并入库"按钮
   - 系统会：
     - 上传文件到 MinIO 存储
     - 自动解析和分块
     - 生成向量并写入 Milvus
     - 保存元数据到 PostgreSQL
   - 需要 10-60 秒（取决于文件大小和CPU）

![Upload](demo-upload.png)

**注意事项**：
- 文件大小限制：100MB
- 建议先用 AI 预分类，提高分类准确度
- 上传后不能直接删除，需要管理员审核

### 3.4 知识浏览（Knowledge List）

按分类树浏览知识库：

#### 操作步骤

1. **分类树导航**
   - 左侧展示完整的分类树
   - 点击分类展开/收起子类
   - 点击具体子类查看该类所有知识

2. **切换视图**
   - 列表视图：紧凑列表，适合快速浏览
   - 卡片视图：大卡片，包含摘要，适合详细浏览

3. **分页**
   - 每页默认 20 条，可修改每页数量
   - 支持跳转到指定页

4. **删除知识**
   - 每行末尾有红色"删除"按钮
   - 点击后弹出二次确认对话框，确认后删除该条目
   - 仅管理员可操作

![KnowledgeList](demo-knowledge-list.png)

### 3.5 知识详情（Knowledge Detail）

查看知识完整信息：

#### 页面内容

- **标题和摘要**
- **完整内容**：原始文档文本
- **元数据**：
  - 分类和子类
  - 所属项目
  - 优先级
  - 标签
  - 创建/更新时间
  - 查看次数、使用次数

- **来源信息**：
  - 手动上传：上传用户
  - 自动沉淀：来源 Agent 和工作流阶段

- **操作**：
  - **下载原始文件**：下载上传时的原始文件
  - **编辑**：修改标题、内容、分类、标签（权限限制）
  - **删除**：点击页头右侧的红色"删除"按钮，确认后删除该条目（仅管理员）

#### 编辑知识

1. 点击"编辑"按钮
2. 修改标题、内容、分类、标签等信息
3. 点击"保存"
4. 系统会重新分块和向量化，检索时可找到更新的内容

### 3.6 审核管理（Review）

**仅项目管理员及以上**可见。

#### 待审核条目来源

- 低质量的自动沉淀知识（AI评分 < 80分）
- 用户标记为草稿的条目

#### 审核步骤

1. 打开"审核"页面，查看待审核列表
2. 点击条目查看详情
3. 选择操作：
   - **通过**：知识条目发布，用户可搜索到
   - **拒绝**：知识条目删除，输入拒绝理由（可选）
   - **待修改**：返回编辑，编辑后重新审核

#### 审核标准

- 内容准确性：知识内容是否正确
- 完整性：是否提供了充分的背景信息
- 分类准确性：分类和标签是否合理
- 重复性：是否与已有知识重复

![Review](demo-review.png)

### 3.7 用户管理（User Management）

**仅超级管理员**可见。

#### 功能

1. **查看用户列表**
   - 显示所有用户的基本信息
   - 支持按用户名、部门、角色筛选

2. **创建用户**
   - 点击"新建用户"
   - 输入用户名、密码、显示名、邮箱、部门、角色
   - 分配初始项目权限

3. **编辑用户**
   - 点击"编辑"按钮
   - 修改角色、部门、是否启用
   - 修改项目权限

4. **删除用户**
   - 点击"删除"按钮
   - 用户将被禁用（逻辑删除，历史数据保留）

### 3.8 项目管理（Project Management）

**仅项目管理员及以上**可见。

#### 操作

1. **查看项目列表**
   - 超管看全部项目
   - 普通用户看自己有权限的项目

2. **创建项目**
   - 输入项目名、描述
   - 点击"创建"

3. **管理项目成员**
   - 为项目分配用户
   - 设置权限（只读/读写/管理）

4. **编辑项目**
   - 修改项目名、描述

5. **删除项目**
   - 仅超管可删除
   - 删除前需要迁移或清理知识条目

---

## 后端API文档

### 4.1 API通用说明

**基础URL**: `http://<服务器IP>/api/v1/`

**认证方式**: JWT Bearer Token

```bash
curl -H "Authorization: Bearer <token>" http://<服务器IP>/api/v1/users/me
```

**请求格式**: JSON

```json
{
  "query": "关键词",
  "category": "需求"
}
```

**响应格式**: JSON

```json
{
  "status": "success",
  "data": { ... },
  "message": "操作成功"
}
```

### 4.2 认证接口

#### 注册

```
POST /auth/register
```

**请求体**：
```json
{
  "username": "user123",
  "password": "password123",
  "display_name": "用户名",
  "email": "user@company.com",
  "department": "研发部"
}
```

**响应**：
```json
{
  "id": 1,
  "username": "user123",
  "display_name": "用户名",
  "role": "user",
  "created_at": "2026-04-22T10:00:00Z"
}
```

#### 登录

```
POST /auth/login
```

**请求体**：
```json
{
  "username": "user123",
  "password": "password123"
}
```

**响应**：
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

#### 获取当前用户

```
GET /auth/me
```

**响应**：
```json
{
  "id": 1,
  "username": "user123",
  "display_name": "用户名",
  "role": "user",
  "department": "研发部",
  "is_active": true,
  "created_at": "2026-04-22T10:00:00Z"
}
```

### 4.3 知识检索接口

#### 检索知识

```
POST /search/
```

**请求体**：
```json
{
  "query": "数字钥匙安全认证",
  "category": "方案",
  "sub_category": null,
  "project_id": 2,
  "top_k": 5,
  "search_mode": "hybrid"
}
```

**参数说明**：
- `query`（必填）：检索查询
- `category`（可选）：分类过滤
- `sub_category`（可选）：子类过滤
- `project_id`（可选）：项目过滤
- `top_k`（可选）：返回结果数，默认 5
- `search_mode`（可选）：检索模式
  - `hybrid`（默认）：混合检索
  - `vector`：仅向量检索
  - `keyword`：仅关键词检索

**响应**：
```json
{
  "results": [
    {
      "entry_id": 123,
      "title": "数字钥匙认证方案对比",
      "content_snippet": "本文档对比了三种认证方案...",
      "category": "方案",
      "sub_category": "数字钥匙",
      "tags": ["认证", "安全", "NFC"],
      "source_type": "manual_upload",
      "score": 0.95
    }
  ],
  "total": 1,
  "query": "数字钥匙安全认证",
  "search_mode": "hybrid"
}
```

### 4.4 知识管理接口

#### 创建知识

```
POST /knowledge/
```

**请求体**：
```json
{
  "title": "GPIO中断配置指南",
  "content": "本文档描述GPIO中断的配置方法...",
  "category": "开发",
  "sub_category": "硬件",
  "project_id": 1,
  "priority": 3,
  "tags": ["GPIO", "中断", "配置"],
  "source_type": "manual_upload"
}
```

**参数说明**：
- `title`（必填）：知识标题
- `content`（必填）：知识内容
- `category`（必填）：分类
- `sub_category`（可选）：子类
- `project_id`（可选）：项目ID
- `priority`（可选）：优先级，0=普通，3=高优先级
- `tags`（可选）：标签数组
- `source_type`（可选）：来源类型
  - `manual_upload`：手动上传（默认）
  - `auto_workflow`：自动沉淀

**响应**：
```json
{
  "id": 456,
  "title": "GPIO中断配置指南",
  "content": "本文档描述GPIO中断的配置方法...",
  "category": "开发",
  "sub_category": "硬件",
  "project_id": 1,
  "priority": 3,
  "tags": ["GPIO", "中断", "配置"],
  "status": "published",
  "quality_score": null,
  "created_at": "2026-04-22T10:00:00Z",
  "updated_at": "2026-04-22T10:00:00Z"
}
```

#### 获取知识列表

```
GET /knowledge/?category=开发&sub_category=硬件&page=1&page_size=20
```

**查询参数**：
- `category`：分类过滤
- `sub_category`：子类过滤
- `project_id`：项目过滤
- `status`：状态过滤（draft/published/archived）
- `page`：页码，默认 1
- `page_size`：每页条数，默认 20，最大 100

**响应**：
```json
{
  "items": [
    {
      "id": 456,
      "title": "GPIO中断配置指南",
      "summary": "本文档描述GPIO中断的配置方法...",
      "category": "开发",
      "sub_category": "硬件",
      "tags": ["GPIO", "中断"],
      "status": "published",
      "created_at": "2026-04-22T10:00:00Z"
    }
  ],
  "total": 128,
  "page": 1,
  "page_size": 20,
  "total_pages": 7
}
```

#### 获取知识详情

```
GET /knowledge/{id}
```

**响应**：
```json
{
  "id": 456,
  "title": "GPIO中断配置指南",
  "content": "本文档详细描述...",
  "summary": "摘要...",
  "category": "开发",
  "sub_category": "硬件",
  "project_id": 1,
  "priority": 3,
  "tags": ["GPIO", "中断", "配置"],
  "source_type": "manual_upload",
  "uploaded_by": 1,
  "status": "published",
  "quality_score": 85.5,
  "view_count": 12,
  "use_count": 3,
  "created_at": "2026-04-22T10:00:00Z",
  "updated_at": "2026-04-22T10:00:00Z"
}
```

#### 更新知识

```
PUT /knowledge/{id}
```

**请求体**（同创建知识，仅更新提供的字段）：
```json
{
  "title": "GPIO中断配置指南（更新版）",
  "tags": ["GPIO", "中断", "配置", "嵌入式"]
}
```

#### 删除知识

```
DELETE /knowledge/{id}
```

**权限**：仅项目管理员及以上

> 删除时会同时清理 Milvus 中对应的向量数据和 PostgreSQL 中的级联记录（VectorChunk、ReviewLog）。

#### 审核知识

```
POST /knowledge/{id}/review
```

**请求体**：
```json
{
  "action": "approve",  // approve/reject/archive
  "comment": "质量很好，已发布"
}
```

### 4.5 文件上传接口

#### 上传文件

```
POST /upload/file
```

**请求格式**：multipart/form-data

**参数**：
- `file`（必填）：上传的文件
- `category`（可选）：分类
- `sub_category`（可选）：子类
- `project_id`（可选）：项目ID
- `priority`（可选）：优先级
- `tags`（可选）：标签（JSON数组字符串）

**curl 示例**：
```bash
curl -X POST "http://<服务器IP>/api/v1/upload/file" \
  -H "Authorization: Bearer <token>" \
  -F "file=@document.pdf" \
  -F "category=开发" \
  -F "sub_category=硬件" \
  -F "project_id=1" \
  -F "priority=3" \
  -F "tags=[\"硬件\",\"配置\"]"
```

**响应**：
```json
{
  "entry_id": 789,
  "file_id": 100,
  "message": "文件上传成功，正在后台处理...",
  "original_filename": "document.pdf",
  "parse_status": "processing"
}
```

### 4.6 统计接口

#### 获取统计数据

```
GET /stats/
```

**响应**：
```json
{
  "total_entries": 256,
  "recent_entries": 12,
  "category_stats": [
    {
      "category": "开发",
      "sub_category": "硬件",
      "count": 45
    },
    {
      "category": "问题",
      "sub_category": "硬件问题",
      "count": 23
    }
  ],
  "source_stats": [
    {
      "source_type": "manual_upload",
      "count": 180
    },
    {
      "source_type": "auto_workflow",
      "count": 76
    }
  ],
  "status_stats": {
    "published": 240,
    "draft": 16,
    "archived": 0
  }
}
```

---

## Docker部署与管理

### 5.1 系统需求

| 资源 | 最低配置 | 推荐配置 |
|------|----------|----------|
| CPU | 8核 | 16核 |
| 内存 | 16GB | 32GB |
| 磁盘 | 100GB SSD | 500GB SSD |
| GPU | 无（可选） | NVIDIA T4/A10 |

### 5.2 快速部署

#### 第一步：克隆项目

```bash
cd /home/shf/workspace-ai
git clone <repo-url> knowledge-base
cd knowledge-base
```

#### 第二步：配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env，修改关键配置：
# - POSTGRES_PASSWORD: 数据库密码
# - JWT_SECRET: JWT密钥（用于生成Token）
# - KIMI_API_KEY: Kimi LLM API密钥（用于AI分类）
# - MINIO_SECRET_KEY: MinIO密钥
```

#### 第三步：准备模型文件

```bash
# 创建模型目录
mkdir -p models/bge-large-zh-v1.5
mkdir -p models/bge-reranker-v2-m3

# 从内网或HuggingFace下载模型文件到对应目录
# 注意：总大小约 3-4GB，请确保有足够磁盘空间
```

#### 第四步：启动所有服务

```bash
# 一键启动
docker compose up -d

# 查看服务状态
docker compose ps

# 输出示例：
# NAME              STATUS         PORTS
# kb-postgres       Up (healthy)   5432/tcp
# kb-etcd           Up (healthy)   2379/tcp
# kb-minio          Up (healthy)   9000-9001/tcp
# kb-milvus         Up (healthy)   19530/tcp, 9091/tcp
# kb-embedding      Up (healthy)   8002/tcp
# kb-backend        Up (healthy)   8000/tcp
# kb-agent          Up (healthy)   8001/tcp
# kb-frontend       Up (healthy)   80/tcp
# kb-nginx          Up (healthy)   80/tcp
```

#### 第五步：初始化数据库

```bash
# 进入容器执行初始化脚本
docker compose exec backend python scripts/init_db.py

# 输出示例：
# ✅ 数据库表创建完成
# ✅ 默认管理员账号创建: admin / admin123
# ✅ 默认项目创建: 公共
# ✅ 默认项目创建: 流媒体
# ✅ 默认项目创建: 数字钥匙
# 🎉 数据库初始化完成！
```

#### 第六步：访问系统

- Web界面：`http://<服务器IP>/`
- API文档：`http://<服务器IP>/docs`
- MinIO Console：`http://<服务器IP>:9001/` （用户名: minioadmin, 密码: minioadmin123）
- Milvus：`http://<服务器IP>:9091/` （健康检查）

### 5.3 服务管理

#### 查看服务日志

```bash
# 查看所有服务日志
docker compose logs -f

# 查看特定服务日志
docker compose logs -f backend
docker compose logs -f embedding-server
docker compose logs -f nginx
```

#### 重启服务

```bash
# 重启所有服务
docker compose restart

# 重启特定服务
docker compose restart backend
docker compose restart embedding-server
```

#### 停止和启动

```bash
# 停止所有服务
docker compose down

# 启动所有服务
docker compose up -d
```

#### 更新服务（重新构建）

```bash
# 重新构建并启动
docker compose up -d --build
```

### 5.4 数据备份和恢复

#### 自动备份

系统已配置每日自动备份脚本 `scripts/backup.sh`：

```bash
# 手动执行备份
cd /home/shf/workspace-ai/knowledge-base
bash scripts/backup.sh

# 设置 crontab 定时备份（建议每天凌晨2点）
# 在 crontab 中添加：
# 0 2 * * * bash scripts/backup.sh
```

备份文件保存在 `backups/` 目录：
- `postgres.sql`：PostgreSQL完整导出
- `minio_data/`：MinIO存储文件
- `.env` 和 `docker-compose.yml`：配置文件

#### 手动备份单个数据库

```bash
# 备份 PostgreSQL
docker compose exec kb-postgres pg_dump -U kb_admin knowledge_base > backup_db.sql

# 备份 MinIO（所有文件）
docker compose cp kb-minio:/data backup_minio_data
```

#### 数据恢复

```bash
# 恢复 PostgreSQL
docker compose exec -T kb-postgres psql -U kb_admin knowledge_base < backup_db.sql

# 恢复 MinIO
docker compose cp backup_minio_data/. kb-minio:/data
docker compose restart kb-minio
```

---

## 系统架构与配置

### 6.1 系统架构图

```
                          公司内网
                            │
                ┌───────────┴───────────┐
                │      Nginx 反向代理     │
                │   (80端口, 负载均衡)    │
                └───────────┬───────────┘
                            │
           ┌────────────────┼────────────────┐
           │                │                │
      ┌────┴────┐    ┌──────┴──────┐   ┌─────┴──────┐
      │ Web前端  │    │ FastAPI后端  │   │ Agent接口   │
      │ (Vue3)   │    │  8000端口    │   │ 8001端口   │
      └─────────┘    └──────┬──────┘   └─────┬──────┘
                            │                │
                ┌───────────┼────────────────┘
                │           │
      ┌─────────┴──┬────────┴─────┬──────────────┐
      │            │              │              │
  ┌───┴───┐  ┌────┴────┐  ┌─────┴─────┐  ┌─────┴──────┐
  │Milvus │  │PostgreSQL│  │   MinIO    │  │ Embedding  │
  │19530  │  │ 5432     │  │ 9000/9001  │  │  8002      │
  └───────┘  └─────────┘  └───────────┘  └────────────┘
```

### 6.2 Docker Compose 服务

#### PostgreSQL

```yaml
postgres:
  image: postgres:16
  container_name: kb-postgres
  ports: ["5432:5432"]
  volumes: ["./data/postgres:/var/lib/postgresql/data"]
  environment:
    POSTGRES_DB: knowledge_base
    POSTGRES_USER: kb_admin
    POSTGRES_PASSWORD: kb_password_2024
```

**用途**：存储用户、权限、知识条目元数据、审核日志

#### Milvus 向量数据库

```yaml
milvus:
  image: milvusdb/milvus:v2.4.0
  container_name: kb-milvus
  ports: ["19530:19530", "9091:9091"]
  volumes: ["./data/milvus:/var/lib/milvus"]
  depends_on: [etcd, minio]
```

**用途**：存储知识分块的向量，支持语义检索

#### MinIO 文件存储

```yaml
minio:
  image: minio/minio:latest
  container_name: kb-minio
  ports: ["9000:9000", "9001:9001"]
  volumes: ["./data/minio:/data"]
```

**用途**：存储上传的原始文件（PDF、Word等）

**访问**：
- API: `http://<服务器IP>:9000`
- Console: `http://<服务器IP>:9001`
- 默认用户名/密码: `minioadmin / minioadmin123`

#### Embedding 服务

```yaml
embedding-server:
  build: ./embedding-server
  container_name: kb-embedding
  ports: ["8002:8002"]
  volumes: ["./models:/models"]
  environment:
    MODEL_PATH: /models/bge-large-zh-v1.5
    RERANKER_MODEL_PATH: /models/bge-reranker-v2-m3
    DEVICE: cpu  # 改为 cuda 以使用 GPU
```

**用途**：提供文本向量化和重排序服务

**接口**：
- `/embed`：将文本转为向量
- `/rerank`：对检索结果重排序
- `/health`：健康检查

#### FastAPI 后端

```yaml
backend:
  build: ./backend
  container_name: kb-backend
  ports: ["8000:8000"]
  environment:
    DATABASE_URL: postgresql+asyncpg://...
    MILVUS_HOST: milvus
    MINIO_ENDPOINT: minio:9000
    EMBEDDING_SERVICE_URL: http://embedding-server:8002
    JWT_SECRET: <来自.env>
    KIMI_API_KEY: <来自.env>
```

**用途**：核心业务逻辑，提供REST API

#### Agent 服务

```yaml
agent-server:
  build: ./agent-server
  container_name: kb-agent
  ports: ["8001:8001"]
  environment:
    BACKEND_URL: http://backend:8000
    AGENT_API_KEY: <来自.env>
```

**用途**：为AI Agent提供工具接口（MCP）

#### Vue3 前端

```yaml
frontend:
  build: ./frontend
  container_name: kb-frontend
  ports: ["3000:80"]
```

**用途**：Web用户界面

#### Nginx 反向代理

```yaml
nginx:
  image: nginx:1.24
  container_name: kb-nginx
  ports: ["80:80"]
  volumes: ["./nginx/nginx.conf:/etc/nginx/nginx.conf:ro"]
```

**路由**：
- `/` → 前端
- `/api/` → 后端API
- `/tools/`, `/mcp/` → Agent服务
- `/docs` → API文档

### 6.3 环境变量配置

`.env` 文件中的关键配置：

```ini
# ============================================
# PostgreSQL
# ============================================
POSTGRES_DB=knowledge_base
POSTGRES_USER=kb_admin
POSTGRES_PASSWORD=kb_password_2024  # ⚠️ 修改为安全密码
POSTGRES_PORT=5432

# ============================================
# Milvus
# ============================================
MILVUS_PORT=19530

# ============================================
# MinIO
# ============================================
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123  # ⚠️ 修改为安全密码
MINIO_API_PORT=9000
MINIO_CONSOLE_PORT=9001

# ============================================
# Embedding 服务
# ============================================
EMBEDDING_PORT=8002

# ============================================
# 后端服务
# ============================================
BACKEND_PORT=8000
JWT_SECRET=60e02699f335e94b1ebdd6ef8950f1640f5938b5f08e60d798591a05779971ec  # ⚠️ 修改为长随机字符串

# ============================================
# LLM API（用于AI分类和质量评分）
# ============================================
KIMI_API_KEY=sk-kimi-...  # 申请 Kimi API密钥
KIMI_BASE_URL=https://api.kimi.com/coding/

# ============================================
# Agent 服务
# ============================================
AGENT_PORT=8001
AGENT_API_KEY=agent-secret-key  # ⚠️ 修改为安全密钥
```

**安全建议**：
1. 部署前修改所有密码和密钥
2. 生成新的 JWT_SECRET：`python -c "import secrets; print(secrets.token_hex(32))"`
3. 生成新的 AGENT_API_KEY：`python -c "import secrets; print(secrets.token_urlsafe(32))"`
4. 妥善保管 .env 文件，不要提交到 Git

### 6.4 网络配置

#### Nginx 配置

文件位置：`nginx/nginx.conf`

主要功能：
- **反向代理**：将HTTP请求转发到对应的后端服务
- **负载均衡**：支持多个后端实例的负载均衡
- **静态资源**：前端资源缓存
- **超时配置**：`proxy_read_timeout 120s`（长上传超时）

#### 防火墙规则（建议）

仅在内网暴露必要端口：

```bash
# 允许内网所有IP访问80端口
iptables -A INPUT -i eth0 -p tcp --dport 80 -s 10.0.0.0/8 -j ACCEPT

# 不允许外网访问
iptables -A INPUT -i eth0 -p tcp --dport 80 -j DROP

# MinIO Console（仅内网管理员）
iptables -A INPUT -i eth0 -p tcp --dport 9001 -s 10.0.0.10 -j ACCEPT
```

---

## Agent集成指南

### 7.1 Agent工具接口概览

知识库为AI Agent提供标准化的工具接口，支持两种调用方式：

1. **REST API**：直接HTTP调用
2. **MCP Server**：通过MCP协议（Claude等Agent原生支持）

### 7.2 认证方式

Agent通过以下方式认证：

#### 方式1：使用JWT Token（推荐）

1. 创建Agent服务账号（超管操作）
2. 使用账号登录获取Token
3. 在请求中使用Token

```bash
# 登录获取 Token
curl -X POST "http://<服务器IP>/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "agent_service",
    "password": "agent_service_password"
  }'

# 响应：
# {
#   "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
#   "token_type": "bearer"
# }
```

2. 在后续请求中使用Token

```bash
curl -X POST "http://<服务器IP>/api/v1/search/" \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{
    "query": "数字钥匙安全认证",
    "category": "方案"
  }'
```

#### 方式2：使用Agent API Key

在 `/tools/` 接口中使用请求头认证：

```bash
curl -X POST "http://<服务器IP>/tools/search_knowledge" \
  -H "X-Agent-Key: <AGENT_API_KEY>" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "GPIO中断配置",
    "category": "开发"
  }'
```

### 7.3 Agent工具列表

#### 工具1：search_knowledge（检索知识）

**用途**：从知识库检索相关知识

**接口**：
- REST: `POST /tools/search_knowledge`
- MCP: 工具名 `search_knowledge`

**请求**：
```json
{
  "query": "数字钥匙安全认证有哪些方案",
  "category": "方案",
  "sub_category": null,
  "project_id": 2,
  "top_k": 5
}
```

**参数**：
- `query`（必填）：检索查询
- `category`（可选）：分类过滤（需求/方案/开发/问题）
- `sub_category`（可选）：子类过滤
- `project_id`（可选）：项目过滤
- `top_k`（可选）：返回结果数，默认5

**响应**：
```json
{
  "results": [
    {
      "entry_id": 123,
      "title": "数字钥匙认证方案对比",
      "content_snippet": "本文档对比了NFC、BLE、Wi-Fi三种认证方案...",
      "category": "方案",
      "sub_category": "数字钥匙",
      "tags": ["认证", "安全", "NFC"],
      "score": 0.95
    }
  ],
  "total": 1
}
```

**使用示例**（Python）：

```python
import httpx

async def search_kb(query):
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "http://<服务器IP>/tools/search_knowledge",
            headers={"X-Agent-Key": "agent-secret-key"},
            json={"query": query, "top_k": 5}
        )
        return resp.json()
```

#### 工具2：save_knowledge（保存知识）

**用途**：将工作流产出物自动保存到知识库（自动沉淀）

**接口**：
- REST: `POST /tools/save_knowledge`
- MCP: 工具名 `save_knowledge`

**请求**：
```json
{
  "title": "GPIO中断处理最佳实践",
  "content": "在开发过程中，我们发现GPIO中断处理需要注意以下几点：1. 中断优先级...2. 中断上下文...",
  "category": "开发",
  "sub_category": "硬件",
  "project_id": 1,
  "priority": 3,
  "tags": ["GPIO", "中断", "最佳实践"],
  "source_agent": "架构师",
  "workflow_stage": "架构设计"
}
```

**参数**：
- `title`（必填）：知识标题
- `content`（必填）：知识内容
- `category`（必填）：分类（需求/方案/开发/问题）
- `sub_category`（可选）：子类
- `project_id`（可选）：项目ID
- `priority`（可选）：优先级，0=普通，3=高优先级
- `tags`（可选）：标签数组
- `source_agent`（可选）：产出该知识的Agent角色（需求员/方案员/架构师/程序员/测试员/修复员/评审员）
- `workflow_stage`（可选）：工作流阶段（需求分析/方案选择/架构设计/代码设计/代码测试/问题修复/代码评审）

**响应**：
```json
{
  "entry_id": 456,
  "title": "GPIO中断处理最佳实践",
  "status": "published",
  "quality_score": 87.5,
  "created_at": "2026-04-22T10:00:00Z"
}
```

**注意**：
- 低质量知识（AI评分 < 80）会进入待审核状态
- 高优先级知识（priority=3）优先级最高

#### 工具3：get_related_issues（获取相关问题）

**用途**：按组件/模块查询历史问题和解决方案

**接口**：
- REST: `POST /tools/get_related_issues`
- MCP: 工具名 `get_related_issues`

**请求**：
```json
{
  "component": "LPSPI驱动",
  "project_id": 1
}
```

**参数**：
- `component`（必填）：组件/模块名称
- `project_id`（可选）：项目ID

**响应**：
```json
{
  "results": [
    {
      "entry_id": 200,
      "title": "LPSPI初始化失败的解决方案",
      "content_snippet": "问题现象：LPSPI初始化返回错误...根因：...",
      "category": "问题",
      "sub_category": "硬件问题",
      "tags": ["LPSPI", "初始化", "驱动"],
      "score": 0.92
    }
  ],
  "total": 1
}
```

#### 工具4：update_knowledge（更新知识）

**用途**：更新已有知识条目的内容、分类、标签等信息

**接口**：
- REST: `POST /tools/update_knowledge`
- MCP: 工具名 `update_knowledge`

**请求**：
```json
{
  "entry_id": 42,
  "title": "更新后的标题",
  "content": "更新后的内容...",
  "tags": ["新标签1", "新标签2"],
  "priority": 3
}
```

**参数**：
- `entry_id`（必填）：知识条目ID
- `title`（可选）：新标题
- `content`（可选）：新内容
- `category`（可选）：新分类（需求/方案/开发/问题）
- `sub_category`（可选）：新子类
- `project_id`（可选）：新项目ID
- `priority`（可选）：新优先级
- `tags`（可选）：新标签列表
- `status`（可选）：新状态（draft/published/archived）

> 只需传入要更新的字段，未传的字段保持不变。

**curl 示例**：
```bash
curl -X POST "http://<服务器IP>/tools/update_knowledge" \
  -H "x-agent-key: <agent-key>" \
  -H "Content-Type: application/json" \
  -d '{
    "entry_id": 42,
    "content": "修正后的内容...",
    "tags": ["GPIO", "中断", "修正"]
  }'
```

**响应**：返回更新后的完整知识条目。

### 7.4 MCP Server 集成

#### Claude.ai 集成

1. **启用MCP模式**

在Claude设置中添加Agent工具：

```json
{
  "tools": [
    {
      "type": "mcp",
      "uri": "http://<服务器IP>:8001/mcp/",
      "name": "knowledge-base"
    }
  ]
}
```

2. **在Claude提示词中声明**

```
你可以使用以下工具来查询企业知识库：

1. search_knowledge(query, category, project_id)
   - 从知识库检索相关知识
   - 使用场景：需要查找历史方案、技术文档、解决方案时

2. save_knowledge(title, content, category, source_agent)
   - 将工作产出自动保存到知识库
   - 使用场景：工作结束时，将重要发现、方案、问题记录保存

3. update_knowledge(entry_id, title, content, tags, ...)
   - 更新已有知识条目的内容、分类、标签等
   - 使用场景：知识内容过时或有误时，直接更新而非重新创建

4. get_related_issues(component, project_id)
   - 查询某组件的历史问题和方案
   - 使用场景：遇到问题时，查找类似问题的解决方案
```

#### 其他Agent框架集成

大多数支持工具调用的Agent框架都可以集成：

- **LangChain**：
  ```python
  from langchain.tools import tool
  
  @tool
  def search_kb(query: str) -> str:
      """Search knowledge base"""
      # 调用 /tools/search_knowledge
  ```

- **LlamaIndex**：
  ```python
  from llama_index.tools import FunctionTool
  
  def search_kb(query: str) -> str:
      pass
  
  tool = FunctionTool.from_defaults(fn=search_kb)
  ```

### 7.5 工作流自动沉淀示例

#### 需求分析阶段

```python
# 需求员Agent工作完成后，自动保存需求规格
await save_knowledge(
    title="客户需求规格 - 数字钥匙v2.0",
    content="客户需求如下：...",
    category="需求",
    sub_category="客户需求",
    source_agent="需求员",
    workflow_stage="需求分析"
)
```

#### 架构设计阶段

```python
# 架构师Agent工作完成后，自动保存架构设计文档
await save_knowledge(
    title="数字钥匙v2.0 - 系统架构设计",
    content="整体架构为微服务架构...",
    category="开发",
    sub_category="架构",
    priority=3,  # 高优先级
    tags=["架构", "微服务", "数字钥匙"],
    source_agent="架构师",
    workflow_stage="架构设计"
)
```

#### 问题修复阶段

```python
# 修复员Agent工作完成后，自动保存问题解决方案
await save_knowledge(
    title="LPSPI初始化失败 - 解决方案",
    content="问题现象：LPSPI初始化返回-1...\n根因：...\n解决方案：...",
    category="问题",
    sub_category="硬件问题",
    tags=["LPSPI", "硬件", "驱动"],
    source_agent="修复员",
    workflow_stage="问题修复"
)
```

---

## 故障排查

### 8.1 常见问题

#### Q1：无法访问Web界面

**症状**：打开 `http://<服务器IP>/` 显示无法连接

**排查步骤**：

1. 检查容器状态
   ```bash
   docker compose ps
   
   # 如果有容器状态不是 Up，查看日志
   docker compose logs <容器名>
   ```

2. 检查Nginx是否正常
   ```bash
   docker compose logs kb-nginx
   
   # 确认是否有错误信息
   ```

3. 检查网络连接
   ```bash
   # 测试后端API是否可用
   curl http://<服务器IP>:8000/health
   
   # 输出应该是：{"status":"healthy","service":"knowledge-base-backend"}
   ```

**解决方案**：
- 重启Nginx容器：`docker compose restart kb-nginx`
- 重启所有容器：`docker compose restart`
- 检查 .env 配置是否正确

#### Q2：登录时提示"用户名或密码错误"

**症状**：无法用默认管理员账号（admin/admin123）登录

**排查步骤**：

1. 检查数据库初始化是否成功
   ```bash
   docker compose exec backend python scripts/init_db.py
   ```

2. 检查数据库中是否有管理员账号
   ```bash
   docker compose exec kb-postgres psql -U kb_admin knowledge_base \
     -c "SELECT * FROM users;"
   ```

**解决方案**：
- 重新运行初始化脚本
- 如果需要重置管理员密码：
  ```bash
  docker compose exec backend python -c "
  import asyncio
  from db.postgres import async_session, engine, Base
  from models.user import User
  from utils.security import hash_password
  
  async def reset():
      async with async_session() as session:
          user = await session.execute(
              select(User).where(User.username=='admin')
          )
          admin = user.scalar_one_or_none()
          if admin:
              admin.password_hash = hash_password('admin123')
              await session.commit()
              print('Password reset')
  
  asyncio.run(reset())
  "
  ```

#### Q3：上传文件后显示"处理失败"

**症状**：上传文件后进度条显示成功，但文件没有出现在知识库

**排查步骤**：

1. 检查后端日志
   ```bash
   docker compose logs backend | tail -50
   
   # 查找错误信息
   ```

2. 检查MinIO是否正常
   ```bash
   curl http://<服务器IP>:9000/minio/health/live
   
   # 应该返回 OK
   ```

3. 检查Embedding服务是否正常
   ```bash
   curl http://<服务器IP>:8002/health
   
   # 应该返回 {"status":"healthy","embed_model_loaded":true,...}
   ```

**常见原因**：
- Embedding模型未加载：检查 `docker compose logs kb-embedding`
- MinIO写入权限问题：检查 docker compose 中的 MinIO 配置
- 磁盘空间不足：`df -h` 检查磁盘

**解决方案**：
- 检查模型文件是否存在：`ls -lh /home/shf/workspace-ai/knowledge-base/models/`
- 重启Embedding服务：`docker compose restart kb-embedding`
- 检查后端配置：确保 EMBEDDING_SERVICE_URL 正确

#### Q4：搜索速度很慢

**症状**：输入查询后需要等待 5-10 秒才能返回结果

**排查步骤**：

1. 检查Milvus健康状态
   ```bash
   curl http://<服务器IP>:9091/healthz
   ```

2. 检查后端日志中的检索耗时
   ```bash
   docker compose logs backend | grep -i "search\|retriev"
   ```

**常见原因**：
- CPU不够，Embedding推理慢：增加 CPU 或使用 GPU
- Milvus索引未建立：正常使用会自动建立
- 知识库数据量很大：需要调整Milvus索引参数

**优化方案**：
- 使用GPU：在 .env 中设置 `DEVICE=cuda`
- 增加 CPU 核心数
- 启用查询缓存（需开发支持）

#### Q5：后端容器频繁重启

**症状**：`docker compose ps` 显示backend容器状态为 "Restarting"

**排查步骤**：

1. 查看详细日志
   ```bash
   docker compose logs backend --tail=100
   ```

2. 常见错误信息及含义：
   - `connection refused`：数据库连接失败
   - `Address already in use`：端口被占用
   - `Out of memory`：内存不足
   - `Cannot connect to Milvus`：Milvus未启动

**解决方案**：
- 检查依赖服务是否都启动了
  ```bash
  docker compose up -d postgres milvus minio embedding-server
  sleep 30
  docker compose up -d backend
  ```

- 检查 .env 配置是否正确
- 增加容器内存限制（在 docker-compose.yml 中）

#### Q6：无法使用AI分类功能

**症状**：点击"AI 预分类"后报错，或没有分类建议

**排查步骤**：

1. 检查 KIMI_API_KEY 是否配置
   ```bash
   grep KIMI_API_KEY .env
   ```

2. 检查后端日志
   ```bash
   docker compose logs backend | grep -i kimi
   ```

**常见原因**：
- API密钥未配置或已过期
- 网络无法连接到Kimi服务
- 模型参数错误

**解决方案**：
- 配置有效的 KIMI_API_KEY
- 测试API连接
  ```bash
  curl -X POST "https://api.kimi.com/coding/v1/chat/completions" \
    -H "Authorization: Bearer $KIMI_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"messages":[{"role":"user","content":"test"}]}'
  ```

### 8.2 性能调优

#### 数据库优化

```bash
# 进入PostgreSQL，运行优化命令
docker compose exec kb-postgres psql -U kb_admin knowledge_base

# VACUUM：清理过期数据
VACUUM ANALYZE;

# 重建索引
REINDEX DATABASE knowledge_base;
```

#### Milvus优化

Milvus已默认配置为单机最优设置，无需额外调优。

#### 检索性能优化

| 优化措施 | 效果 | 难度 |
|---------|------|------|
| 使用GPU | 提升10倍+ | 中 |
| 增加CPU | 提升2-3倍 | 低 |
| 调整Milvus nlist参数 | 提升5-20% | 高 |
| 启用查询缓存 | 提升50%+ | 高 |

### 8.3 安全检查

#### 定期安全检查清单

- [ ] 定期修改 JWT_SECRET 和 AGENT_API_KEY
- [ ] 检查 .env 文件权限：`chmod 600 .env`
- [ ] 验证只有内网IP可访问：使用防火墙规则
- [ ] 定期备份数据库：`bash scripts/backup.sh`
- [ ] 检查文件上传类型白名单：禁用可能危险的文件类型
- [ ] 审计日志：定期查看操作记录

#### 修改默认密码

```bash
# 修改 .env 中的以下项：
# POSTGRES_PASSWORD
# MINIO_SECRET_KEY
# JWT_SECRET
# AGENT_API_KEY

# 然后重启服务
docker compose down
docker compose up -d
```

### 8.4 获取帮助

遇到问题时的获取帮助渠道：

1. **查看日志**
   ```bash
   # 全部服务
   docker compose logs -f
   
   # 特定服务
   docker compose logs <service-name> --tail=100
   ```

2. **检查健康状态**
   ```bash
   # 后端
   curl http://<服务器IP>/health
   
   # Embedding
   curl http://<服务器IP>:8002/health
   
   # API文档
   http://<服务器IP>/docs
   ```

3. **联系技术支持**
   - 项目文档：/home/shf/workspace-ai/knowledge-base/技术方案.md
   - 工作计划：/home/shf/workspace-ai/knowledge-base/工作计划.md
   - 联系系统管理员

---

## 附录：API快速参考

### API 端点速查表

| 功能 | 方法 | 路径 | 权限 |
|------|------|------|------|
| 注册 | POST | /api/v1/auth/register | 公开 |
| 登录 | POST | /api/v1/auth/login | 公开 |
| 当前用户 | GET | /api/v1/auth/me | 用户 |
| 检索知识 | POST | /api/v1/search/ | 用户 |
| 知识列表 | GET | /api/v1/knowledge/ | 用户 |
| 知识详情 | GET | /api/v1/knowledge/{id} | 用户 |
| 创建知识 | POST | /api/v1/knowledge/ | 用户 |
| 更新知识 | PUT | /api/v1/knowledge/{id} | 用户 |
| 删除知识 | DELETE | /api/v1/knowledge/{id} | 管理员 |
| 审核知识 | POST | /api/v1/knowledge/{id}/review | 管理员 |
| 上传文件 | POST | /api/v1/upload/file | 用户 |
| 统计数据 | GET | /api/v1/stats/ | 用户 |
| 用户列表 | GET | /api/v1/users/ | 超管 |
| 项目列表 | GET | /api/v1/projects/ | 用户 |
| 创建项目 | POST | /api/v1/projects/ | 管理员 |
| Agent工具 | POST | /tools/search_knowledge | Agent |
| Agent工具 | POST | /tools/save_knowledge | Agent |
| Agent工具 | POST | /tools/get_related_issues | Agent |

### cURL 常用示例

```bash
# 登录
curl -X POST "http://localhost/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'

# 检索
curl -X POST "http://localhost/api/v1/search/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "关键词",
    "top_k": 5
  }'

# 上传文件
curl -X POST "http://localhost/api/v1/upload/file" \
  -H "Authorization: Bearer <token>" \
  -F "file=@document.pdf" \
  -F "category=开发"

# Agent调用
curl -X POST "http://localhost/tools/search_knowledge" \
  -H "X-Agent-Key: agent-secret-key" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "GPIO配置",
    "top_k": 5
  }'
```

---

## 文档版本和更新记录

| 版本 | 日期 | 更新内容 |
|------|------|----------|
| 1.0 | 2026-04-22 | 初版发布 |

---

**文档结束**
