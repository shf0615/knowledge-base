"""
AI 辅助分类（调用 Kimi API）
根据文档内容自动建议分类、子类、标签
"""

import json
import logging
from typing import Dict, Optional

from openai import AsyncOpenAI

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class AutoClassifier:
    """AI 辅助分类器"""

    SYSTEM_PROMPT = """你是一个知识分类助手。根据用户提供的文档标题和内容摘要，判断该文档的分类信息。

知识库分类体系如下：
- 需求：系统需求、测试需求、客户需求
- 方案：流媒体、数字钥匙（或其他项目方案）
- 开发：架构、硬件、组件、应用
- 问题：架构问题、硬件问题、组件问题、应用问题

请返回 JSON 格式：
{
    "category": "需求|方案|开发|问题",
    "sub_category": "具体子类",
    "project": "流媒体|数字钥匙|公共|未知",
    "priority": 0,
    "suggested_tags": ["标签1", "标签2"],
    "confidence": 0.85
}

注意：
- priority: 0=普通, 3=高优先级（涉及架构或硬件核心知识时标为3）
- confidence: 你对分类结果的置信度，0-1之间
- 仅返回 JSON，不要包含其他文字"""

    def __init__(self):
        if settings.KIMI_API_KEY:
            self.client = AsyncOpenAI(
                api_key=settings.KIMI_API_KEY,
                base_url=settings.KIMI_BASE_URL,
            )
        else:
            self.client = None

    async def classify(self, title: str, content: str, max_content_len: int = 2000) -> Dict:
        """对文档进行自动分类"""
        if not self.client:
            logger.warning("Kimi API key not set, returning default classification")
            return self._default_classification()

        # 截取前 N 字符
        content_preview = content[:max_content_len] if len(content) > max_content_len else content

        try:
            response = await self.client.chat.completions.create(
                model=settings.KIMI_MODEL,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": f"文档标题：{title}\n\n内容摘要：\n{content_preview}"},
                ],
                temperature=0.1,
                response_format={"type": "json_object"},
            )

            result_text = response.choices[0].message.content
            result = json.loads(result_text)
            return result

        except Exception as e:
            logger.error(f"Auto classification failed: {e}")
            return self._default_classification()

    @staticmethod
    def _default_classification() -> Dict:
        return {
            "category": "开发",
            "sub_category": "应用",
            "project": "公共",
            "priority": 0,
            "suggested_tags": [],
            "confidence": 0.0,
        }


# 全局实例
auto_classifier = AutoClassifier()
