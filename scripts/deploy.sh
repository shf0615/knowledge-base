#!/bin/bash
# ============================================
# 企业知识库 - 一键部署脚本
# 使用方式: bash scripts/deploy.sh
# ============================================

set -e
cd "$(dirname "$0")/.."
PROJECT_DIR=$(pwd)

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info()  { echo -e "${BLUE}[INFO]${NC} $1"; }
log_ok()    { echo -e "${GREEN}[✅]${NC} $1"; }
log_warn()  { echo -e "${YELLOW}[⚠️]${NC} $1"; }
log_error() { echo -e "${RED}[❌]${NC} $1"; }

echo ""
echo "============================================"
echo "  企业知识库 - 一键部署脚本"
echo "  项目目录: $PROJECT_DIR"
echo "============================================"
echo ""

# ============================================
# 1. 检查 Docker 环境
# ============================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " [1/8] 检查 Docker 环境"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if ! command -v docker &> /dev/null; then
    log_error "Docker 未安装"
    log_info "安装 Docker:"
    echo "  curl -fsSL https://get.docker.com | sh"
    echo "  sudo usermod -aG docker \$USER"
    echo "  newgrp docker"
    exit 1
fi

if ! docker info &> /dev/null; then
    log_warn "Docker 服务未启动或当前用户无权限"
    log_info "尝试启动 Docker..."
    sudo systemctl start docker 2>/dev/null || {
        log_error "无法启动 Docker，请手动执行:"
        echo "  sudo systemctl start docker"
        echo "  sudo usermod -aG docker \$USER"
        exit 1
    }
fi

# 检查 docker compose
if docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
else
    log_error "Docker Compose 未安装"
    log_info "安装: sudo apt install docker-compose-plugin"
    exit 1
fi

DOCKER_VER=$(docker version --format '{{.Server.Version}}' 2>/dev/null || echo "unknown")
COMPOSE_VER=$($COMPOSE_CMD version --short 2>/dev/null || echo "unknown")
log_ok "Docker $DOCKER_VER, Compose $COMPOSE_VER"

# ============================================
# 2. 检查系统资源
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " [2/8] 检查系统资源"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 检查内存 (建议 >= 8GB)
TOTAL_MEM_KB=$(grep MemTotal /proc/meminfo 2>/dev/null | awk '{print $2}')
TOTAL_MEM_GB=$((TOTAL_MEM_KB / 1024 / 1024))
if [ "$TOTAL_MEM_GB" -lt 8 ] 2>/dev/null; then
    log_warn "内存 ${TOTAL_MEM_GB}GB，建议 >= 8GB（Embedding 模型加载需要较多内存）"
else
    log_ok "内存 ${TOTAL_MEM_GB}GB"
fi

# 检查磁盘空间 (建议 >= 20GB)
AVAIL_DISK_GB=$(df -BG "$PROJECT_DIR" | tail -1 | awk '{print $4}' | tr -d 'G')
if [ "$AVAIL_DISK_GB" -lt 20 ] 2>/dev/null; then
    log_warn "磁盘剩余 ${AVAIL_DISK_GB}GB，建议 >= 20GB"
else
    log_ok "磁盘剩余 ${AVAIL_DISK_GB}GB"
fi

# ============================================
# 3. 检查端口占用
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " [3/8] 检查端口占用"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

PORTS_TO_CHECK="80 3000 5432 8000 8001 8002 9000 9001 19530"
PORT_CONFLICT=false

for port in $PORTS_TO_CHECK; do
    # 排除自身容器占用的端口
    PID=$(ss -tlnp 2>/dev/null | grep ":${port} " | head -1 | grep -oP 'pid=\K\d+' || true)
    if [ -n "$PID" ]; then
        PROC=$(ps -p "$PID" -o comm= 2>/dev/null || echo "unknown")
        # docker-proxy 是 Docker 自身占用，不算冲突
        if [ "$PROC" != "docker-proxy" ]; then
            log_warn "端口 $port 被 $PROC (PID: $PID) 占用"
            PORT_CONFLICT=true
        fi
    fi
done

if [ "$PORT_CONFLICT" = true ]; then
    log_warn "存在端口冲突，可能影响部署。继续? (y/N)"
    read -r answer
    if [ "$answer" != "y" ] && [ "$answer" != "Y" ]; then
        log_info "已取消部署"
        exit 0
    fi
else
    log_ok "所有端口可用"
fi

# ============================================
# 4. 配置环境变量
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " [4/8] 配置环境变量"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ ! -f .env ]; then
    cp .env.example .env
    # 生成随机 JWT_SECRET
    JWT_SECRET=$(openssl rand -hex 32 2>/dev/null || cat /dev/urandom | tr -dc 'a-zA-Z0-9' | fold -w 64 | head -n 1)
    sed -i "s|JWT_SECRET=.*|JWT_SECRET=${JWT_SECRET}|" .env
    log_warn ".env 从模板创建，请确认 KIMI_API_KEY 等配置"
else
    log_ok ".env 已存在"
fi

# 检查关键配置
KIMI_KEY=$(grep "^KIMI_API_KEY=" .env | cut -d'=' -f2)
if [ -z "$KIMI_KEY" ] || [ "$KIMI_KEY" = "your-kimi-api-key" ]; then
    log_warn "KIMI_API_KEY 未配置，AI 辅助功能（分类、质量评分）将不可用"
fi

# ============================================
# 5. 创建数据目录
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " [5/8] 创建数据目录"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

mkdir -p data/postgres data/milvus data/minio data/etcd models backups
log_ok "数据目录就绪"

# ============================================
# 6. 检查 Embedding 模型
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " [6/8] 检查 Embedding 模型"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

NEED_DOWNLOAD=false
if [ ! -d "models/bge-large-zh-v1.5" ] || [ -z "$(ls -A models/bge-large-zh-v1.5 2>/dev/null)" ]; then
    log_warn "bge-large-zh-v1.5 模型不存在"
    NEED_DOWNLOAD=true
fi
if [ ! -d "models/bge-reranker-v2-m3" ] || [ -z "$(ls -A models/bge-reranker-v2-m3 2>/dev/null)" ]; then
    log_warn "bge-reranker-v2-m3 模型不存在"
    NEED_DOWNLOAD=true
fi

if [ "$NEED_DOWNLOAD" = true ]; then
    log_info "开始下载模型（总计约 2GB，请耐心等待）..."

    # 优先用 huggingface-cli，其次用 python
    if command -v huggingface-cli &> /dev/null; then
        huggingface-cli download BAAI/bge-large-zh-v1.5 --local-dir models/bge-large-zh-v1.5
        huggingface-cli download BAAI/bge-reranker-v2-m3 --local-dir models/bge-reranker-v2-m3
    else
        # 安装 huggingface_hub
        pip install -q huggingface_hub 2>/dev/null || pip3 install -q huggingface_hub 2>/dev/null || {
            log_error "无法安装 huggingface_hub，请手动下载模型到 models/ 目录"
            log_info "  pip install huggingface_hub"
            log_info "  huggingface-cli download BAAI/bge-large-zh-v1.5 --local-dir models/bge-large-zh-v1.5"
            log_info "  huggingface-cli download BAAI/bge-reranker-v2-m3 --local-dir models/bge-reranker-v2-m3"
            exit 1
        }

        python3 -c "
from huggingface_hub import snapshot_download
print('下载 bge-large-zh-v1.5...')
snapshot_download('BAAI/bge-large-zh-v1.5', local_dir='./models/bge-large-zh-v1.5')
print('下载 bge-reranker-v2-m3...')
snapshot_download('BAAI/bge-reranker-v2-m3', local_dir='./models/bge-reranker-v2-m3')
" || {
            log_error "模型下载失败，请检查网络或配置 HuggingFace 镜像:"
            log_info "  export HF_ENDPOINT=https://hf-mirror.com"
            exit 1
        }
    fi
    log_ok "模型下载完成"
else
    log_ok "Embedding 模型已就绪"
fi

# ============================================
# 7. 修复已知依赖问题 & 构建启动
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " [7/8] 构建并启动所有服务"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 修复 passlib + bcrypt 兼容性问题
if ! grep -q "^bcrypt==" backend/requirements.txt 2>/dev/null; then
    log_info "修复 bcrypt 版本兼容性..."
    sed -i '/^passlib\[bcrypt\]/a bcrypt==4.0.1' backend/requirements.txt
fi

# 修复 nginx.conf（确保有 events + http 块）
if ! grep -q "^events" nginx/nginx.conf 2>/dev/null; then
    log_info "修复 nginx 配置..."
    cat > nginx/nginx.conf << 'NGINX_EOF'
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server kb-backend:8000;
    }

    upstream frontend {
        server kb-frontend:80;
    }

    upstream agent_server {
        server kb-agent:8001;
    }

    server {
        listen 80;
        server_name _;

        client_max_body_size 100M;

        # 前端
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        }

        # 后端 API
        location /api/ {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_read_timeout 120s;
        }

        # 后端健康检查
        location /health {
            proxy_pass http://backend;
        }

        # Agent 接口
        location /tools/ {
            proxy_pass http://agent_server;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        # MCP 接口
        location /mcp/ {
            proxy_pass http://agent_server;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        # API 文档
        location /docs {
            proxy_pass http://backend;
        }
        location /openapi.json {
            proxy_pass http://backend;
        }
    }
}
NGINX_EOF
fi

# 停止旧容器（如果有）
log_info "停止旧容器..."
$COMPOSE_CMD down 2>/dev/null || true

# 构建并启动
log_info "构建镜像（首次构建约 5-10 分钟）..."
$COMPOSE_CMD build --parallel 2>&1 | tail -5

log_info "启动所有服务..."
$COMPOSE_CMD up -d

# 等待基础设施就绪
log_info "等待基础设施启动..."
sleep 10

# 等待后端健康（依赖 embedding 模型加载）
log_info "等待服务就绪（Embedding 模型加载需要 1-3 分钟）..."
MAX_WAIT=300
WAITED=0
while [ $WAITED -lt $MAX_WAIT ]; do
    if curl -sf http://localhost:8000/health > /dev/null 2>&1; then
        log_ok "后端服务就绪"
        break
    fi
    sleep 5
    WAITED=$((WAITED + 5))
    printf "\r  等待中... ${WAITED}s / ${MAX_WAIT}s"
done
echo ""

if [ $WAITED -ge $MAX_WAIT ]; then
    log_warn "后端启动超时，可能仍在加载模型，请稍后检查:"
    echo "  $COMPOSE_CMD logs -f backend"
    echo "  $COMPOSE_CMD logs -f embedding-server"
fi

# ============================================
# 8. 初始化数据库 & 创建管理员
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " [8/8] 初始化数据库"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 通过 API 注册管理员账号
REGISTER_RESP=$(curl -s -X POST http://localhost:8000/api/v1/auth/register \
    -H "Content-Type: application/json" \
    -d '{"username": "admin", "password": "admin123", "email": "admin@example.com"}' 2>/dev/null || echo "")

if echo "$REGISTER_RESP" | grep -q '"username".*"admin"'; then
    log_ok "管理员账号创建成功: admin / admin123"
elif echo "$REGISTER_RESP" | grep -qi "exist\|duplicate\|已存在"; then
    log_ok "管理员账号已存在，跳过"
else
    log_warn "管理员账号创建结果: $REGISTER_RESP"
    log_info "可手动注册: curl -X POST http://localhost:8000/api/v1/auth/register -H 'Content-Type: application/json' -d '{\"username\":\"admin\",\"password\":\"admin123\",\"email\":\"admin@example.com\"}'"
fi

# ============================================
# 最终状态检查
# ============================================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " 服务状态"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
$COMPOSE_CMD ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null || $COMPOSE_CMD ps

# 获取局域网 IP
LOCAL_IP=$(hostname -I | awk '{print $1}')

echo ""
echo "============================================"
echo -e "  ${GREEN}🎉 部署完成！${NC}"
echo "============================================"
echo ""
echo "  访问地址:"
echo "  ┌─────────────────────────────────────────┐"
echo "  │  Web 界面:     http://${LOCAL_IP}        │"
echo "  │  API 文档:     http://${LOCAL_IP}/docs   │"
echo "  │  MinIO 控制台: http://${LOCAL_IP}:9001   │"
echo "  ├─────────────────────────────────────────┤"
echo "  │  管理员账号:   admin                     │"
echo "  │  管理员密码:   admin123                  │"
echo "  │  MinIO 账号:   minioadmin / minioadmin123│"
echo "  └─────────────────────────────────────────┘"
echo ""
echo "  常用命令:"
echo "  查看状态:   $COMPOSE_CMD ps"
echo "  查看日志:   $COMPOSE_CMD logs -f [服务名]"
echo "  停止服务:   $COMPOSE_CMD down"
echo "  重启服务:   $COMPOSE_CMD restart"
echo "  备份数据:   bash scripts/backup.sh"
echo ""
