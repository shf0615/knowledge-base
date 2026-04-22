# 知识库管理系统

基于 FastAPI + Vue 3 + Milvus 的企业知识库管理系统，支持文档上传、向量检索、AI 辅助分类与质量评分。

## 系统架构

| 服务 | 技术栈 | 说明 |
|------|--------|------|
| frontend | Vue 3 + Element Plus | Web 前端 |
| backend | FastAPI + SQLAlchemy | 后端 API |
| embedding-server | Sentence Transformers | 文本向量化 |
| agent-server | FastAPI | AI Agent 服务 |
| postgres | PostgreSQL 16 | 关系数据库 |
| milvus | Milvus 2.4 | 向量数据库 |
| minio | MinIO | 对象存储（文件） |
| nginx | Nginx 1.24 | 反向代理 |

## 部署要求

- Docker 及 Docker Compose
- 内存 >= 8GB（Milvus 和 Embedding 模型较占内存）
- 磁盘 >= 20GB

## 一键部署

```bash
git clone <仓库地址>
cd knowledge-base
bash scripts/deploy.sh
```

脚本会自动完成：环境检查 → 端口检测 → 生成 `.env` → 创建数据目录 → 下载 Embedding 模型 → 构建镜像 → 启动服务 → 创建管理员账号。

全程无需手动干预（模型下载约 2GB，首次部署约 10-15 分钟）。

## 手动部署

### 1. 获取代码

```bash
git clone <仓库地址>
cd knowledge-base
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，按需修改以下关键配置：

```ini
# 数据库密码（建议修改）
POSTGRES_PASSWORD=kb_password_2024

# JWT 密钥（必须修改，可用 openssl rand -hex 32 生成）
JWT_SECRET=your-super-secret-jwt-key-change-this

# MinIO 密码（建议修改）
MINIO_SECRET_KEY=minioadmin123

# Kimi API Key（AI 分类/评分功能需要）
KIMI_API_KEY=

# 默认管理员账号密码（可选，默认 admin / admin123）
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
```

### 3. 准备 Embedding 模型

模型文件不包含在代码仓库中，需手动下载到 `models/` 目录：

```bash
mkdir -p models

# 下载 BGE 中文 Embedding 模型
# 方式一：从 HuggingFace
git lfs install
git clone https://huggingface.co/BAAI/bge-large-zh-v1.5 models/bge-large-zh-v1.5

# 方式二：从 ModelScope（国内更快）
git clone https://modelscope.cn/models/BAAI/bge-large-zh-v1.5 models/bge-large-zh-v1.5

# 下载 Reranker 模型
git clone https://huggingface.co/BAAI/bge-reranker-v2-m3 models/bge-reranker-v2-m3
```

### 4. 启动服务

```bash
docker compose up -d
```

首次启动需要构建镜像，耗时较长。启动顺序由依赖关系自动管理：

```
postgres/etcd/minio → milvus → embedding-server → backend → agent-server/frontend → nginx
```

### 5. 验证部署

```bash
# 查看所有服务状态
docker compose ps

# 检查后端健康
curl http://localhost:8000/health

# 检查 Embedding 服务
curl http://localhost:8002/health
```

### 6. 访问系统

| 地址 | 说明 |
|------|------|
| http://localhost | Web 界面（通过 Nginx） |
| http://localhost:3000 | Web 界面（直接访问） |
| http://localhost:8000/docs | 后端 API 文档 |
| http://localhost:9001 | MinIO 控制台 |

默认管理员账号：`admin` / `admin123`（首次启动自动创建，角色为 superadmin）。

## 目录结构

```
knowledge-base/
├── docker-compose.yml       # 服务编排
├── .env.example             # 环境变量模板
├── backend/                 # 后端 API 服务
├── frontend/                # 前端 Vue 项目
├── embedding-server/        # Embedding 向量化服务
├── agent-server/            # AI Agent 服务
├── nginx/                   # Nginx 反向代理配置
├── scripts/                 # 辅助脚本
├── models/                  # Embedding 模型文件（需手动下载，不入仓库）
└── data/                    # 运行时数据（自动生成，不入仓库）
    ├── postgres/
    ├── milvus/
    ├── minio/
    └── etcd/
```

## 常用运维命令

```bash
# 查看日志
docker compose logs -f backend
docker compose logs -f embedding-server

# 重启单个服务
docker compose restart backend

# 重新构建并部署前端
docker compose build --no-cache frontend && docker compose up -d frontend

# 停止所有服务
docker compose down

# 停止并清除数据（谨慎操作）
docker compose down -v
```

## 数据备份

```bash
# 备份 PostgreSQL
docker exec kb-postgres pg_dump -U kb_admin knowledge_base > backup.sql

# 恢复 PostgreSQL
cat backup.sql | docker exec -i kb-postgres psql -U kb_admin knowledge_base
```

MinIO 文件和 Milvus 向量数据存储在 `data/` 目录下，可直接备份该目录。
