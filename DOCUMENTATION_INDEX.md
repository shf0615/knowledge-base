# 企业级 AI 知识库系统 — 文档索引

## 📚 文档总览

本项目包含完整的系统文档和使用指南，以下是所有文档的索引和使用指南。

---

## 📖 核心文档

### 1. **USER_MANUAL.md** ⭐ 必读
**长度**: 1819行 (43KB)  
**适用人群**: 所有用户、管理员、开发者、运维人员  
**内容**:
- 系统概述和核心功能介绍
- 快速开始指南（访问、登录、账号）
- 前端功能详解（8个页面，每个都有操作步骤和截图引用）
- 后端API完整文档（28个端点，含请求/响应示例）
- Docker部署和服务管理
- 系统架构和配置详解
- Agent集成指南（3个工具详解、MCP、Python示例）
- 故障排查（6个常见问题、性能调优、安全检查）
- 快速参考（API速查表、cURL命令）

**何时使用**:
- 👤 **普通用户**: 第3-4章（前端功能）
- 👨‍💼 **管理员**: 第3-5章（前端功能、用户管理、部署）
- 🔧 **运维人员**: 第5-6章（部署、故障排查、安全）
- 👨‍💻 **开发者**: 第4、7章（API、Agent集成）

---

### 2. **EXPLORATION_SUMMARY.md** 📊 概览文档
**长度**: 800行 (15KB)  
**适用人群**: 技术决策者、项目经理、快速了解系统的人  
**内容**:
- 探索范围总结（覆盖所有13个方面）
- 核心功能总览（10个方面）
- 前端功能矩阵（8个页面、路由、功能、权限）
- 后端API总结（28个端点分类）
- Agent工具列表（3个工具）
- 核心业务模块（8个）
- 数据库设计（7个表）
- Docker服务编排（9个服务）
- 功能矩阵（按用户角色、按功能类型）
- 关键知识点（检索流程、处理管道、权限模型、自动沉淀）
- 系统性能指标
- 部署清单和安全建议

**何时使用**:
- 项目初期快速了解系统
- 系统设计审查
- 性能评估和容量规划
- 向领导汇报系统功能

---

### 3. **技术方案.md** 🏗️ 技术设计文档
**长度**: 767行 (31KB)  
**来源**: 项目原始设计文档  
**内容**:
- 系统定位和目标（双路径写入、精准检索、权限隔离）
- 知识分类体系（四层分类）
- 整体架构图
- 技术选型说明（所有组件的选择理由）
- 服务器需求和成本
- 文档处理管道（支持15+文件类型）
- 检索引擎设计（混合检索、4种检索模式）
- 用户权限系统（5种角色）
- Agent工具接口（MCP/REST）
- 知识自动沉淀机制（7个工作流阶段）
- 知识质量管理
- 数据库完整设计（SQL语句）
- 部署方案（Docker Compose）
- 安全设计

**何时使用**:
- 深入理解系统设计
- 自定义开发时参考
- 架构评审
- 性能优化参考

---

### 4. **工作计划.md** 📋 开发计划
**长度**: 213行 (18KB)  
**来源**: 项目原始开发计划  
**内容**:
- 8周分阶段开发计划
- 每周详细任务和验收标准
- 里程碑汇总
- 人员分工建议
- 技术学习路线
- 风险评估和应对措施

**何时使用**:
- 了解项目开发进度
- 学习技术栈
- 评估工期和资源
- 风险预判

---

### 5. **.env.example** ⚙️ 环境配置
**长度**: 44行  
**内容**:
- PostgreSQL 配置（数据库、用户、密码、端口）
- Milvus 配置（端口）
- MinIO 配置（密钥、端口）
- Embedding 配置（端口）
- 后端配置（端口、JWT密钥）
- Kimi API 配置（LLM服务）
- Agent 配置（端口、API密钥）

**何时使用**:
- 部署时复制和修改
- 了解所有配置项
- 安全密钥管理

---

### 6. **docker-compose.yml** 🐳 Docker编排文件
**长度**: 177行  
**内容**:
- 9个服务定义（PostgreSQL、Milvus、MinIO、Embedding、Backend、Agent、Frontend、Nginx、Etcd）
- 每个服务的镜像、端口、卷挂载、环境变量
- 健康检查配置
- 服务依赖关系
- 网络配置

**何时使用**:
- Docker部署时使用
- 理解服务依赖
- 自定义服务配置
- 调试容器问题

---

### 7. **nginx/nginx.conf** 🌐 反向代理配置
**长度**: 69行  
**内容**:
- 4个上游服务（frontend、backend、agent_server）
- 5个路由规则：
  - `/` → 前端
  - `/api/` → API
  - `/tools/`, `/mcp/` → Agent工具
  - `/docs`, `/openapi.json` → API文档
- 请求头传递和超时配置
- 100MB 文件上传限制

**何时使用**:
- 调整路由规则
- 修改超时时间
- 添加新的后端服务
- SSL/HTTPS配置

---

### 8. **scripts/** 🛠️ 运维脚本

#### init_db.py
- 创建所有数据库表
- 插入默认管理员账号（admin/admin123）
- 创建默认项目（公共、流媒体、数字钥匙）

#### backup.sh
- 备份 PostgreSQL
- 备份 MinIO 数据
- 备份配置文件
- 压缩和轮转（保留30天）

#### deploy.sh
- 完整部署脚本

---

## 📊 文档关系图

```
USER_MANUAL.md (最常用)
    ├─ 普通用户 → 第3章（前端功能）
    ├─ 管理员 → 第3、5、6章（管理功能）
    ├─ 运维人员 → 第5、6、8章（部署、故障排查）
    └─ 开发者 → 第4、7章（API、Agent集成）

EXPLORATION_SUMMARY.md (快速了解)
    └─ 项目概览、功能总结、性能指标

技术方案.md (深入理解)
    └─ 详细的技术设计、算法、数据库设计

工作计划.md (项目管理)
    └─ 开发进度、人员分工、风险评估

.env.example & docker-compose.yml (部署时)
    └─ 环境配置、服务编排

nginx/nginx.conf & scripts/ (运维时)
    └─ 网络配置、自动化脚本
```

---

## 🎯 快速导航

### "我是普通用户，想使用系统"
1. 打开 **USER_MANUAL.md** 第3章（前端功能指南）
2. 按步骤操作：登录 → 检索 → 上传 → 浏览

### "我是管理员，需要管理用户和项目"
1. 打开 **USER_MANUAL.md** 第3章（用户/项目管理页面）
2. 参考第2章的用户角色权限
3. 查看第5章的权限隔离模型

### "我需要部署这个系统"
1. 阅读 **EXPLORATION_SUMMARY.md** 中的"部署清单"
2. 打开 **USER_MANUAL.md** 第5章（部署与管理）
3. 按照 **docker-compose.yml** 配置环境
4. 运行 **scripts/init_db.py** 初始化数据库

### "我是开发者，需要集成Agent"
1. 打开 **USER_MANUAL.md** 第7章（Agent集成指南）
2. 了解3个工具的功能和参数
3. 参考Python/LangChain示例代码
4. 查看API文档：http://<IP>/docs

### "系统出现问题，我需要排查"
1. 打开 **USER_MANUAL.md** 第8章（故障排查）
2. 找到类似的问题，按照步骤排查
3. 查看Docker日志：`docker compose logs`
4. 参考技术方案文档理解系统设计

### "我想深入理解系统架构"
1. 打开 **EXPLORATION_SUMMARY.md** 的"核心功能总览"
2. 阅读 **技术方案.md** 的详细设计部分
3. 查看数据库设计、API文档、工作流
4. 研究代码实现

---

## 📈 文档对应的代码位置

### USER_MANUAL.md 第3章（前端功能）
对应代码：`frontend/src/views/*.vue`
- Login.vue → 登录页
- Dashboard.vue → 仪表板
- Search.vue → 知识检索
- Upload.vue → 文件上传
- KnowledgeList.vue → 知识列表
- KnowledgeDetail.vue → 知识详情
- Review.vue → 审核管理
- UserManage.vue → 用户管理
- ProjectManage.vue → 项目管理

### USER_MANUAL.md 第4章（后端API）
对应代码：`backend/api/*.py`
- auth.py → 认证API
- knowledge.py → 知识CRUD
- search.py → 检索API
- upload.py → 上传API
- stats.py → 统计API
- users.py → 用户管理
- projects.py → 项目管理

### USER_MANUAL.md 第7章（Agent集成）
对应代码：`agent-server/main.py`
- search_knowledge → 工具1
- save_knowledge → 工具2
- get_related_issues → 工具3

### EXPLORATION_SUMMARY.md（核心模块）
对应代码：`backend/core/*.py`
- document_parser.py → 文档解析
- chunker.py → 智能分块
- embedder.py → 向量化
- retriever.py → 混合检索
- auto_classifier.py → AI分类
- quality_scorer.py → 质量评分
- knowledge_pipeline.py → 处理管道

---

## 🔍 按需求查找文档

| 需求 | 查看文档 | 章节 |
|------|----------|------|
| 了解系统功能 | EXPLORATION_SUMMARY.md | 核心功能总览 |
| 学习前端操作 | USER_MANUAL.md | 第3章 |
| 调用API | USER_MANUAL.md | 第4章 + /docs |
| 部署系统 | USER_MANUAL.md | 第5章 |
| 理解架构 | USER_MANUAL.md | 第6章 |
| 集成Agent | USER_MANUAL.md | 第7章 |
| 故障排查 | USER_MANUAL.md | 第8章 |
| 系统设计细节 | 技术方案.md | 全文 |
| 开发进度 | 工作计划.md | 全文 |
| 快速参考 | USER_MANUAL.md | 第9章 |

---

## 💾 文档维护

### 版本信息
- **当前版本**: 1.0
- **更新时间**: 2026-04-22
- **覆盖范围**: 完整系统功能和所有文件

### 文档更新时机
- 新增功能后更新
- 系统架构重大改动后更新
- 发现文档错误立即更新
- 定期审查和完善

### 如何贡献文档
1. 修改对应的 .md 文件
2. 保持格式一致
3. 更新本索引文件
4. 提交 Pull Request

---

## 🎓 学习路径

### 初学者（第一次使用）
1. 阅读 EXPLORATION_SUMMARY.md（5分钟）
2. 阅读 USER_MANUAL.md 第1-2章（10分钟）
3. 按照 USER_MANUAL.md 第3章操作（20分钟）
4. ✅ 能够基本使用系统

### 管理员（需要管理系统）
1. 阅读 EXPLORATION_SUMMARY.md（5分钟）
2. 阅读 USER_MANUAL.md 第2、6章（30分钟）
3. 按照 USER_MANUAL.md 第5章部署（60分钟）
4. 学习 USER_MANUAL.md 第3章的管理功能（30分钟）
5. ✅ 能够独立运维系统

### 开发者（需要集成或扩展）
1. 阅读 EXPLORATION_SUMMARY.md（10分钟）
2. 阅读 USER_MANUAL.md 第4、6、7章（60分钟）
3. 研究 技术方案.md（60分钟）
4. 查看源代码和运行示例（120分钟）
5. ✅ 能够进行开发和集成

### 架构师（需要理解设计）
1. 阅读 EXPLORATION_SUMMARY.md（10分钟）
2. 深入阅读 技术方案.md（120分钟）
3. 查看 USER_MANUAL.md 第6章（30分钟）
4. 分析代码实现（180分钟）
5. ✅ 掌握系统完整设计

---

## 📞 获取帮助

### 常见问题
参考 **USER_MANUAL.md** 第8章（故障排查）

### 功能疑问
查看对应章节的详细说明

### 部署问题
1. 检查 .env 配置
2. 查看 docker compose logs
3. 参考 USER_MANUAL.md 第8章

### 技术支持
- 项目代码：/home/shf/workspace-ai/knowledge-base/
- API文档：http://<IP>/docs（部署后访问）
- 技术方案：技术方案.md

---

**文档版本**: 1.0  
**最后更新**: 2026-04-22  
**维护者**: 知识库项目组
