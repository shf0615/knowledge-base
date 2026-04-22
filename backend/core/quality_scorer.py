"""
知识质量评分（调用 Kimi API）
对自动沉淀的知识进行质量评估
"""

import json
import logging
from typing import Optional

from openai import AsyncOpenAI

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class QualityScorer:
    """知识质量评分器"""

    SYSTEM_PROMPT = """你是一个知识质量评审专家。请对以下知识条目进行质量评分（0-100分）。

评分维度：
- 完整性（30分）：内容是否完整，有无关键信息缺失
- 准确性（30分）：描述是否准确，有无明显错误
- 可用性（20分）：是否有实际参考价值，是否可被其他人复用
- 结构性（20分）：组织是否清晰，是否便于理解

请返回 JSON 格式：
{
    "score": 85,
    "completeness": 25,
    "accuracy": 28,
    "usability": 18,
    "structure": 14,
    "feedback": "简短的改进建议"
}

仅返回 JSON。"""

    def __init__(self):
        if settings.KIMI_API_KEY:
            self.client = AsyncOpenAI(
                api_key=settings.KIMI_API_KEY,
                base_url=settings.KIMI_BASE_URL,
            )
        else:
            self.client = None

    async def score(self, title: str, content: str) -> dict:
        if not self.client:
            return {"score": 80, "feedback": "LLM 未配置，默认评分"}

        try:
            content_preview = content[:3000]
            response = await self.client.chat.completions.create(
                model=settings.KIMI_MODEL,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": f"标题：{title}\n\n内容：\n{content_preview}"},
                ],
                temperature=0.1,
                response_format={"type": "json_object"},
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"Quality scoring failed: {e}")
            return {"score": 80, "feedback": f"评分失败: {str(e)}"}


quality_scorer = QualityScorer()
