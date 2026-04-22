"""
Agent 工具接口服务
提供 REST API 和 MCP Server 供 Agent 集群读写知识库
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional, List

import httpx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BACKEND_URL = "http://backend:8000"
AGENT_API_KEY = "agent-secret-key"


@asynccontextmanager
async def lifespan(app: FastAPI):
    import os
    global BACKEND_URL, AGENT_API_KEY
    BACKEND_URL = os.getenv("BACKEND_URL", BACKEND_URL)
    AGENT_API_KEY = os.getenv("AGENT_API_KEY", AGENT_API_KEY)
    yield


app = FastAPI(title="Knowledge Base Agent Server", lifespan=lifespan)


# ============================================
# 认证
# ============================================

def verify_agent_key(x_agent_key: str = Header(...)):
    if x_agent_key != AGENT_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid agent key")
    return x_agent_key


# ============================================
# 请求/响应模型
# ============================================

class SearchKnowledgeRequest(BaseModel):
    query: str
    category: Optional[str] = None
    sub_category: Optional[str] = None
    project_id: Optional[int] = None
    top_k: int = 5


class SaveKnowledgeRequest(BaseModel):
    title: str
    content: str
    category: str
    sub_category: Optional[str] = None
    project_id: Optional[int] = None
    priority: int = 0
    tags: Optional[List[str]] = None
    source_agent: Optional[str] = None
    workflow_stage: Optional[str] = None


class UpdateKnowledgeRequest(BaseModel):
    entry_id: int
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    sub_category: Optional[str] = None
    project_id: Optional[int] = None
    priority: Optional[int] = None
    tags: Optional[List[str]] = None
    status: Optional[str] = None


class GetRelatedIssuesRequest(BaseModel):
    component: str
    project_id: Optional[int] = None


# ============================================
# Agent 登录获取 Token
# ============================================

_agent_token: Optional[str] = None


async def get_agent_token() -> str:
    """用 Agent 服务账号登录后端获取 JWT Token"""
    global _agent_token
    if _agent_token:
        return _agent_token

    async with httpx.AsyncClient(timeout=10.0) as client:
        # 先尝试注册 Agent 账号
        try:
            await client.post(f"{BACKEND_URL}/api/v1/auth/register", json={
                "username": "agent_service",
                "password": "agent_service_password",
                "display_name": "Agent 服务账号",
            })
        except Exception:
            pass

        # 登录
        resp = await client.post(f"{BACKEND_URL}/api/v1/auth/login", json={
            "username": "agent_service",
            "password": "agent_service_password",
        })
        resp.raise_for_status()
        _agent_token = resp.json()["access_token"]
        return _agent_token


async def backend_request(method: str, path: str, **kwargs) -> dict:
    """向后端发请求，带上 Agent Token"""
    token = await get_agent_token()
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.request(method, f"{BACKEND_URL}{path}", headers=headers, **kwargs)
        resp.raise_for_status()
        return resp.json()


# ============================================
# API 端点
# ============================================

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "agent-server"}


@app.post("/tools/search_knowledge")
async def search_knowledge(req: SearchKnowledgeRequest, _=Header(None, alias="x-agent-key")):
    """Agent 工具：检索知识库"""
    result = await backend_request("POST", "/api/v1/search/", json={
        "query": req.query,
        "category": req.category,
        "sub_category": req.sub_category,
        "project_id": req.project_id,
        "top_k": req.top_k,
        "search_mode": "hybrid",
    })
    return result


@app.post("/tools/save_knowledge")
async def save_knowledge(req: SaveKnowledgeRequest, _=Header(None, alias="x-agent-key")):
    """Agent 工具：保存知识到知识库（自动沉淀）"""
    result = await backend_request("POST", "/api/v1/knowledge/", json={
        "title": req.title,
        "content": req.content,
        "category": req.category,
        "sub_category": req.sub_category,
        "project_id": req.project_id,
        "priority": req.priority,
        "tags": req.tags,
        "source_type": "auto_workflow",
        "source_agent": req.source_agent,
        "workflow_stage": req.workflow_stage,
    })
    return result


@app.post("/tools/update_knowledge")
async def update_knowledge(req: UpdateKnowledgeRequest, _=Header(None, alias="x-agent-key")):
    """Agent 工具：更新已有知识条目"""
    update_data = req.model_dump(exclude_unset=True, exclude={"entry_id"})
    result = await backend_request("PUT", f"/api/v1/knowledge/{req.entry_id}", json=update_data)
    return result


@app.post("/tools/get_related_issues")
async def get_related_issues(req: GetRelatedIssuesRequest, _=Header(None, alias="x-agent-key")):
    """Agent 工具：获取相关历史问题"""
    result = await backend_request("POST", "/api/v1/search/", json={
        "query": req.component,
        "category": "问题",
        "project_id": req.project_id,
        "top_k": 10,
        "search_mode": "hybrid",
    })
    return result


# ============================================
# MCP Server 兼容端点
# ============================================

@app.get("/mcp/tools")
async def list_mcp_tools():
    """返回 MCP 工具列表"""
    return {
        "tools": [
            {
                "name": "search_knowledge",
                "description": "从知识库中检索相关知识。支持按分类过滤：需求(系统/测试/客户)、方案(流媒体/数字钥匙)、开发(架构/硬件/组件/应用)、问题(架构/硬件/组件/应用)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "检索查询"},
                        "category": {"type": "string", "enum": ["需求", "方案", "开发", "问题"]},
                        "sub_category": {"type": "string"},
                        "project_id": {"type": "integer"},
                        "top_k": {"type": "integer", "default": 5},
                    },
                    "required": ["query"],
                },
            },
            {
                "name": "save_knowledge",
                "description": "将工作产出物保存到知识库（工作流自动沉淀）",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "content": {"type": "string"},
                        "category": {"type": "string"},
                        "sub_category": {"type": "string"},
                        "project_id": {"type": "integer"},
                        "source_agent": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["title", "content", "category"],
                },
            },
            {
                "name": "get_related_issues",
                "description": "获取某组件/模块的相关历史问题和解决方案",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "component": {"type": "string", "description": "组件/模块名称"},
                        "project_id": {"type": "integer"},
                    },
                    "required": ["component"],
                },
            },
            {
                "name": "update_knowledge",
                "description": "更新已有知识条目的内容、分类、标签等信息。需要提供知识条目ID和要更新的字段。",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "entry_id": {"type": "integer", "description": "知识条目ID"},
                        "title": {"type": "string", "description": "新标题"},
                        "content": {"type": "string", "description": "新内容"},
                        "category": {"type": "string", "enum": ["需求", "方案", "开发", "问题"]},
                        "sub_category": {"type": "string"},
                        "project_id": {"type": "integer"},
                        "priority": {"type": "integer"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                        "status": {"type": "string", "enum": ["draft", "published", "archived"]},
                    },
                    "required": ["entry_id"],
                },
            },
        ]
    }


@app.post("/mcp/call")
async def call_mcp_tool(request: dict):
    """MCP 工具调用入口"""
    tool_name = request.get("name")
    arguments = request.get("arguments", {})

    if tool_name == "search_knowledge":
        return await search_knowledge(SearchKnowledgeRequest(**arguments))
    elif tool_name == "save_knowledge":
        return await save_knowledge(SaveKnowledgeRequest(**arguments))
    elif tool_name == "get_related_issues":
        return await get_related_issues(GetRelatedIssuesRequest(**arguments))
    elif tool_name == "update_knowledge":
        return await update_knowledge(UpdateKnowledgeRequest(**arguments))
    else:
        raise HTTPException(status_code=400, detail=f"Unknown tool: {tool_name}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
