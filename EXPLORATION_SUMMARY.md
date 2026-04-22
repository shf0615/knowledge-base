# 知识库系统 — 完整功能探索总结

## 📋 探索范围

本次对 `/home/shf/workspace-ai/knowledge-base` 的彻底探索覆盖了以下所有方面：

✅ 技术方案文档 (技术方案.md)  
✅ 工作计划文档 (工作计划.md)  
✅ 环境配置 (.env.example)  
✅ Docker编排 (docker-compose.yml)  
✅ 后端API (8个模块)  
✅ 前端路由和页面 (8个视图)  
✅ 核心业务逻辑 (8个模块)  
✅ Agent服务接口  
✅ Embedding服务  
✅ Nginx反向代理配置  
✅ 数据库模型 (7个表)  
✅ 运维脚本 (初始化、备份、部署)  

---

## 🎯 核心功能总览

### 1. 系统架构

**技术栈**：
- **后端**：FastAPI (Python) + PostgreSQL + Milvus + MinIO
- **前端**：Vue3 + Element Plus + Vite
- **部署**：Docker Compose (一键部署)
- **AI模型**：BGE-Large-zh-v1.5 (Embedding) + BGE-Reranker-v2-m3 (重排序)

**服务拓扑**：
```
Nginx (80) ──→ Frontend (Vue3) + Backend API (FastAPI) + Agent Server (FastAPI)
                       ↓              ↓                        ↓
                    静态资源    PostgreSQL/Milvus/MinIO    工具接口(MCP)
                                    ↓
                            Embedding服务 (8002)
```

### 2. 前端功能 (8个主要页面)

| 页面 | 路由 | 功能 | 用户类型 |
|------|------|------|----------|
| **登录** | /login | JWT认证、密码登录 | 所有人 |
| **仪表板** | /dashboard | 统计数据、图表展示、知识概览 | 所有人 |
| **检索** | /search | 混合检索、分类过滤、结果展示 | 所有人 |
| **上传** | /upload | 文件上传、AI分类建议、进度显示 | 普通用户+ |
| **知识列表** | /knowledge | 分类树浏览、列表/卡片切换 | 所有人 |
| **知识详情** | /knowledge/:id | 完整内容、元数据、文件下载 | 所有人 |
| **审核** | /review | 待审核列表、通过/拒绝/修改 | 管理员+ |
| **用户管理** | /users | 用户CRUD、角色分配、项目权限 | 超管 |
| **项目管理** | /projects | 项目CRUD、成员管理 | 管理员+ |

### 3. 后端API (28个主要端点)

#### 认证模块 (3个)
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录 (返回JWT Token)
- `GET /api/v1/auth/me` - 获取当前用户信息

#### 知识管理 (7个)
- `GET /api/v1/knowledge/` - 知识列表 (支持分类、状态、项目过滤、分页)
- `GET /api/v1/knowledge/{id}` - 知识详情
- `POST /api/v1/knowledge/` - 创建知识
- `PUT /api/v1/knowledge/{id}` - 更新知识
- `DELETE /api/v1/knowledge/{id}` - 删除知识
- `POST /api/v1/knowledge/{id}/review` - 审核知识 (approve/reject/archive)
- 关联：向量化、分块、全文索引

#### 检索模块 (1个)
- `POST /api/v1/search/` - 混合检索 (向量+关键词+重排序, 返回Top-K)

#### 上传模块 (1个)
- `POST /api/v1/upload/file` - 文件上传 (触发处理管道, 异步处理)

#### 统计模块 (1个)
- `GET /api/v1/stats/` - 知识库统计 (总量、分类分布、来源分布、最近新增)

#### 用户管理 (2+个)
- `GET /api/v1/users/` - 用户列表 (超管)
- `PUT /api/v1/users/{id}` - 编辑用户

#### 项目管理 (3+个)
- `GET /api/v1/projects/` - 项目列表
- `POST /api/v1/projects/` - 创建项目
- `POST /api/v1/projects/assign` - 分配用户到项目

### 4. Agent工具接口 (3个工具)

#### Tool 1: search_knowledge
```
REST: POST /tools/search_knowledge
MCP:  工具名 search_knowledge
```
- 从知识库检索相关知识
- 支持分类、子类、项目、top_k 过滤
- 返回：标题、内容片段、相关度、标签

#### Tool 2: save_knowledge
```
REST: POST /tools/save_knowledge
MCP:  工具名 save_knowledge
```
- 将工作流产出物自动保存到知识库（自动沉淀）
- 参数：title, content, category, sub_category, priority, tags, source_agent, workflow_stage
- AI自动评分，低质量进入待审核

#### Tool 3: get_related_issues
```
REST: POST /tools/get_related_issues
MCP:  工具名 get_related_issues
```
- 按组件/模块查询历史问题和解决方案
- 参数：component, project_id

### 5. 核心业务模块 (8个)

| 模块 | 功能 | 关键技术 |
|------|------|----------|
| **document_parser.py** | 文档解析 | PyMuPDF/python-docx/tree-sitter/openpyxl |
| **chunker.py** | 智能分块 | 按章节/函数/固定大小+重叠 |
| **embedder.py** | 向量化 | 调用Embedding服务 (BGE-large-zh-v1.5) |
| **retriever.py** | 混合检索 | 向量检索(Milvus) + 关键词(PostgreSQL) + 重排序 |
| **auto_classifier.py** | AI分类 | 调用Kimi LLM，返回分类/标签/优先级/置信度 |
| **quality_scorer.py** | 质量评分 | 评分<80进入待审核 |
| **knowledge_pipeline.py** | 处理管道 | 串联：解析→分块→向量化→入库 |
| **核心数据流** | 完整流程 | 上传→存MinIO→解析→分块→向量化→写Milvus+PostgreSQL |

### 6. 数据库设计 (7个表)

#### PostgreSQL 表结构

| 表名 | 主要字段 | 用途 |
|------|----------|------|
| **users** | id, username, password_hash, role, is_active, created_at | 用户账号管理 |
| **projects** | id, name, description | 项目管理 |
| **user_projects** | user_id, project_id, permission | 用户-项目权限关联 |
| **knowledge_entries** | id, title, content, category, sub_category, project_id, status, quality_score, source_type, source_agent | 知识条目主表 |
| **vector_chunks** | id, entry_id, chunk_text, milvus_id, token_count | 分块记录（关联Milvus向量ID） |
| **files** | id, original_name, minio_path, file_type, checksum_md5, parse_status | 原始文件记录 |
| **review_logs** | id, entry_id, reviewer_id, action, comment, created_at | 审核日志 |

#### Milvus 向量索引
```
Collection: knowledge_vectors
- id (PRIMARY, INT64)
- entry_id, chunk_id (INT64)
- embedding (FLOAT_VECTOR, dim=1024)
- category, sub_category, project_id, priority (元数据)
- Index: IVF_FLAT, COSINE相似度
```

### 7. Docker服务编排

| 服务 | 镜像 | 端口 | 用途 |
|------|------|------|------|
| **postgres** | postgres:16 | 5432 | 结构化数据存储 |
| **milvus** | milvusdb/milvus:v2.4.0 | 19530 | 向量数据库 |
| **minio** | minio/minio:latest | 9000/9001 | 文件存储 + Console |
| **etcd** | quay.io/coreos/etcd | 2379 | Milvus依赖 |
| **embedding-server** | 自定义 | 8002 | Embedding推理服务 |
| **backend** | 自定义 | 8000 | FastAPI后端 |
| **agent-server** | 自定义 | 8001 | Agent工具接口 |
| **frontend** | 自定义 | 3000 | Vue3前端 |
| **nginx** | nginx:1.24 | 80 | 反向代理 |

### 8. 环境变量配置

关键配置项（.env）：

```ini
# 数据库
POSTGRES_DB=knowledge_base
POSTGRES_USER=kb_admin
POSTGRES_PASSWORD=<安全密码>
POSTGRES_PORT=5432

# Milvus
MILVUS_PORT=19530

# MinIO
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=<安全密码>
MINIO_API_PORT=9000

# 后端
BACKEND_PORT=8000
JWT_SECRET=<64字符随机密钥>
KIMI_API_KEY=<LLM API密钥>

# Agent
AGENT_PORT=8001
AGENT_API_KEY=<Agent密钥>

# Embedding
EMBEDDING_PORT=8002
DEVICE=cpu (或 cuda)
```

### 9. Nginx配置

```
80端口 ──→ 前端 (/)
       ──→ API代理 (/api/ → 8000)
       ──→ Agent工具 (/tools/ → 8001)
       ──→ MCP接口 (/mcp/ → 8001)
       ──→ API文档 (/docs → 8000)
```

### 10. 运维脚本

| 脚本 | 功能 |
|------|------|
| **init_db.py** | 初始化数据库、创建表、插入默认管理员和项目 |
| **backup.sh** | 每日自动备份 PostgreSQL + MinIO + 配置文件，30天轮转 |
| **deploy.sh** | 完整部署脚本（Git同步、配置检查、启动服务） |

---

## 📊 功能矩阵

### 按用户角色

| 功能 | 超管 | 项目管理员 | 普通用户 | 只读用户 | Agent |
|------|------|----------|---------|---------|-------|
| 检索知识 | ✅ | ✅ | ✅ | ✅ | ✅ |
| 上传文件 | ✅ | ✅ | ✅ | ❌ | ❌ |
| 编辑知识 | ✅ | ✅ | ✅ | ❌ | ❌ |
| 审核知识 | ✅ | ✅ | ❌ | ❌ | ❌ |
| 管理用户 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 管理项目 | ✅ | ✅ | ❌ | ❌ | ❌ |
| 自动沉淀 | ✅ | ✅ | ❌ | ❌ | ✅ |
| 查看统计 | ✅ | ✅ | ✅ | ✅ | ❌ |

### 按功能类型

#### 用户端功能
- ✅ 知识检索 (混合、过滤、排序)
- ✅ 文件上传 (异步处理、AI分类)
- ✅ 知识浏览 (分类树、卡片/列表切换)
- ✅ 知识详情 (完整内容、元数据、下载)
- ✅ 统计看板 (数据展示、趋势分析)

#### 管理端功能
- ✅ 知识审核 (待审核列表、通过/拒绝)
- ✅ 用户管理 (CRUD、角色分配、权限设置)
- ✅ 项目管理 (CRUD、成员分配)
- ✅ 操作审计 (谁、什么时候、做了什么)

#### AI集成功能
- ✅ 自动沉淀 (工作流产出自动入库)
- ✅ 自动分类 (AI建议分类和标签)
- ✅ 质量评分 (AI评分低质量知识)
- ✅ MCP工具 (Claude等Agent原生支持)

---

## 🔍 文档清单

已生成的完整用户手册包含：

1. **系统概述** (2000字)
   - 系统定位、核心功能、分类体系
   - 用户角色权限说明

2. **快速开始** (1500字)
   - 访问方式、登录流程、默认账号
   - 用户角色详解

3. **前端功能指南** (6000字)
   - 8个页面详细操作说明
   - 检索模式、上传流程、权限控制
   - 屏幕截图引用位置

4. **后端API文档** (5000字)
   - 28个API端点完整说明
   - 请求/响应格式、参数说明
   - cURL示例、错误处理

5. **Docker部署与管理** (4000字)
   - 快速部署6步骤
   - 服务启停、日志查看、数据备份
   - 故障排查常见问题

6. **系统架构与配置** (5000字)
   - 架构图、服务拓扑
   - 9个Docker服务详解
   - 环境变量配置、Nginx路由
   - 安全检查清单

7. **Agent集成指南** (5000字)
   - 认证方式、工具列表
   - 3个工具详细说明
   - MCP Server集成
   - Python/LangChain示例

8. **故障排查** (3000字)
   - 6个常见问题 (访问、登录、上传、搜索、重启、分类)
   - 性能调优建议
   - 安全检查清单
   - 获取帮助渠道

9. **快速参考** (1500字)
   - API端点速查表
   - cURL常用命令

**总计**：1819行、42KB的完整用户手册

---

## 🎓 关键知识点

### 1. 检索引擎工作流

```
用户输入 "GPIO配置"
    ↓
向量检索 (Milvus)
    ├─ 将查询转为向量 (BGE-large-zh-v1.5)
    ├─ 在Milvus中检索Top-50
    └─ 返回：ID、分数、元数据
    ↓
关键词检索 (PostgreSQL)
    ├─ 使用tsvector全文索引
    ├─ BM25排序
    └─ 返回：ID、相关度
    ↓
结果合并、去重
    ↓
Reranker重排序 (BGE-Reranker-v2-m3)
    ├─ 对合并结果进行精细排序
    └─ 返回最终Top-K
```

### 2. 文件处理管道

```
1. 上传 → MinIO
2. 解析 → 提取文本、结构
3. 分块 → 按章节/函数/固定大小
4. 向量化 → 调用Embedding服务
5. 入库 → PostgreSQL元数据 + Milvus向量
6. 质量评分 → AI评分，<80进待审核
```

### 3. 权限隔离模型

```
User (角色) ──→ Projects (多个) ──→ Knowledge Entries (多个)
   ↓                                      ↓
superadmin: 全部权限              可见所有项目的知识
project_admin: 项目权限           可见所属项目的知识
user: 普通用户权限                可见所属项目的知识
readonly: 只读权限                仅查看，不可修改
agent: 服务账号权限               按项目隔离的API访问
```

### 4. 自动沉淀机制

```
工作流阶段          产出物              Agent角色       入库分类
需求分析    →  需求规格文档    →   需求员   →  需求/客户需求
方案选择    →  方案对比文档    →   方案员   →  方案/[项目]
架构设计    →  架构设计文档    →   架构师   →  开发/架构
代码设计    →  代码+设计说明   →   程序员   →  开发/组件
代码测试    →  测试报告        →   测试员   →  需求/测试需求
问题修复    →  问题分析+方案   →   修复员   →  问题/[类型]
代码评审    →  评审意见        →   评审员   →  开发/[类型]
```

---

## 📈 系统性能指标

| 指标 | 值 | 备注 |
|------|-----|------|
| 最大并发用户 | 10-50人 | 单机配置 |
| Embedding推理时间 | <500ms (CPU) / <50ms (GPU) | 单个文本块 |
| 混合检索响应时间 | <2秒 | Top-5结果 |
| 文件上传处理时间 | 10-60秒 | 取决于文件大小 |
| 最大文件大小 | 100MB | 可配置 |
| 向量维度 | 1024 | BGE-large-zh-v1.5 |
| Milvus支持 | 100万+ 向量 | 16GB内存 |
| PostgreSQL最大行数 | 1000万+ | 标准配置 |

---

## 💾 部署清单

### 部署前准备

- [ ] 8核CPU、16GB内存服务器 (推荐16核32GB)
- [ ] 100GB+ SSD空间
- [ ] Docker + Docker Compose v2
- [ ] 内网访问权限
- [ ] Kimi LLM API密钥（用于AI分类）

### 部署步骤

- [ ] 克隆项目
- [ ] 修改 .env 密钥和密码
- [ ] 下载BGE模型文件 (3-4GB)
- [ ] `docker compose up -d`
- [ ] `docker compose exec backend python scripts/init_db.py`
- [ ] 验证各服务健康状态
- [ ] 创建初始用户和项目
- [ ] 冷启动数据预置

### 上线前检查

- [ ] 修改默认密码 (admin/admin123)
- [ ] 配置防火墙规则 (仅内网访问)
- [ ] 设置备份crontab (建议每天2点)
- [ ] 配置监控告警
- [ ] 用户培训

---

## 🔐 安全建议

1. **网络隔离**：仅内网访问，禁用公网暴露
2. **认证加固**：
   - 修改所有默认密码
   - 定期轮换 JWT_SECRET
   - 启用Token刷新机制
3. **权限控制**：
   - 按最小权限原则分配
   - 项目级别隔离
   - 定期审计权限
4. **数据保护**：
   - 定期备份 (每日)
   - 备份加密存储
   - 测试恢复流程
5. **审计日志**：
   - 记录所有操作
   - 定期检查异常
   - 长期保存

---

## 📞 技术支持资源

| 资源 | 位置 | 用途 |
|------|------|------|
| 用户手册 | USER_MANUAL.md (本目录) | 日常使用指南 |
| 技术方案 | 技术方案.md | 系统设计细节 |
| 工作计划 | 工作计划.md | 开发里程碑 |
| API文档 | http://<IP>/docs | 交互式API调试 |
| Docker日志 | `docker compose logs` | 故障排查 |

---

## ✨ 特色亮点

1. **完全私有化部署**：数据不出公司网络，Embedding本地运行
2. **双路径写入**：用户上传 + Agent自动沉淀，知识持续积累
3. **精准检索**：混合检索+重排序，找到你需要的知识
4. **AI增强**：自动分类、质量评分、智能建议
5. **项目隔离**：支持多项目，灵活的权限控制
6. **开发友好**：FastAPI自动生成API文档、完整的工具接口
7. **运维简单**：Docker一键部署、自动备份、监控友好
8. **易于扩展**：模块化设计，支持自定义分类和工作流

---

**文档版本**: 1.0  
**更新时间**: 2026-04-22  
**覆盖范围**: 完整系统功能  
**用户群体**: 所有用户、管理员、开发者、运维人员

