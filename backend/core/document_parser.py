"""
文档解析模块
支持：PDF、Word、Markdown、代码文件、Excel、PPT、纯文本
"""

import os
import logging
from typing import List, Dict
from pathlib import Path

logger = logging.getLogger(__name__)


class ParsedDocument:
    """解析后的文档"""
    def __init__(self, text: str, metadata: Dict = None, sections: List[Dict] = None):
        self.text = text
        self.metadata = metadata or {}
        self.sections = sections or []  # [{"title": "...", "content": "...", "level": 1}]


class DocumentParser:
    """文档解析器"""

    PARSERS = {}

    @classmethod
    def parse(cls, file_path: str, file_type: str = None) -> ParsedDocument:
        if file_type is None:
            file_type = Path(file_path).suffix.lstrip(".").lower()

        parser_map = {
            "pdf": cls._parse_pdf,
            "docx": cls._parse_docx,
            "doc": cls._parse_docx,
            "md": cls._parse_markdown,
            "txt": cls._parse_text,
            "c": cls._parse_code, "h": cls._parse_code,
            "cpp": cls._parse_code, "hpp": cls._parse_code,
            "py": cls._parse_code,
            "java": cls._parse_code, "go": cls._parse_code,
            "rs": cls._parse_code, "js": cls._parse_code,
            "ts": cls._parse_code,
            "json": cls._parse_text, "yaml": cls._parse_text,
            "yml": cls._parse_text, "xml": cls._parse_text,
            "csv": cls._parse_text,
            "xlsx": cls._parse_excel, "xls": cls._parse_excel,
            "pptx": cls._parse_pptx, "ppt": cls._parse_pptx,
        }

        parser_fn = parser_map.get(file_type, cls._parse_text)
        try:
            return parser_fn(file_path)
        except Exception as e:
            logger.error(f"Failed to parse {file_path}: {e}")
            # 降级为纯文本尝试
            return cls._parse_text(file_path)

    @staticmethod
    def _parse_pdf(file_path: str) -> ParsedDocument:
        import fitz  # PyMuPDF

        doc = fitz.open(file_path)
        sections = []
        full_text_parts = []

        for page_num, page in enumerate(doc):
            text = page.get_text("text")
            if text.strip():
                full_text_parts.append(text)
                sections.append({
                    "title": f"第{page_num + 1}页",
                    "content": text.strip(),
                    "level": 1,
                })

        doc.close()
        return ParsedDocument(
            text="\n\n".join(full_text_parts),
            metadata={"pages": len(sections)},
            sections=sections,
        )

    @staticmethod
    def _parse_docx(file_path: str) -> ParsedDocument:
        from docx import Document

        doc = Document(file_path)
        sections = []
        full_text_parts = []
        current_section = {"title": "文档开头", "content": "", "level": 0}

        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue

            # 检测标题
            if para.style.name.startswith("Heading"):
                if current_section["content"]:
                    sections.append(current_section)
                level = int(para.style.name.replace("Heading ", "")) if para.style.name != "Heading" else 1
                current_section = {"title": text, "content": "", "level": level}
            else:
                current_section["content"] += text + "\n"

            full_text_parts.append(text)

        if current_section["content"]:
            sections.append(current_section)

        return ParsedDocument(
            text="\n".join(full_text_parts),
            sections=sections,
        )

    @staticmethod
    def _parse_markdown(file_path: str) -> ParsedDocument:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        sections = []
        current_section = {"title": "", "content": "", "level": 0}

        for line in content.split("\n"):
            if line.startswith("#"):
                if current_section["content"].strip():
                    sections.append(current_section)
                level = len(line) - len(line.lstrip("#"))
                title = line.lstrip("#").strip()
                current_section = {"title": title, "content": "", "level": level}
            else:
                current_section["content"] += line + "\n"

        if current_section["content"].strip():
            sections.append(current_section)

        return ParsedDocument(text=content, sections=sections)

    @staticmethod
    def _parse_code(file_path: str) -> ParsedDocument:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        # 简单按函数/类分段
        sections = []
        ext = Path(file_path).suffix.lower()
        filename = Path(file_path).name

        # 通用：按空行分隔的块来分段
        blocks = content.split("\n\n")
        for i, block in enumerate(blocks):
            block = block.strip()
            if block:
                # 尝试提取函数/类名作为标题
                title = f"{filename} - 块{i+1}"
                first_line = block.split("\n")[0]
                if any(kw in first_line for kw in ["def ", "class ", "function ", "fn ", "func ", "void ", "int ", "static "]):
                    title = first_line.strip()[:100]
                sections.append({"title": title, "content": block, "level": 1})

        return ParsedDocument(
            text=content,
            metadata={"language": ext.lstrip(".")},
            sections=sections,
        )

    @staticmethod
    def _parse_excel(file_path: str) -> ParsedDocument:
        from openpyxl import load_workbook

        wb = load_workbook(file_path, read_only=True)
        sections = []
        full_text_parts = []

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows_text = []
            for row in ws.iter_rows(values_only=True):
                cells = [str(c) if c is not None else "" for c in row]
                row_text = " | ".join(cells)
                if row_text.strip(" |"):
                    rows_text.append(row_text)

            if rows_text:
                content = "\n".join(rows_text)
                sections.append({"title": f"Sheet: {sheet_name}", "content": content, "level": 1})
                full_text_parts.append(content)

        wb.close()
        return ParsedDocument(text="\n\n".join(full_text_parts), sections=sections)

    @staticmethod
    def _parse_pptx(file_path: str) -> ParsedDocument:
        from pptx import Presentation

        prs = Presentation(file_path)
        sections = []
        full_text_parts = []

        for i, slide in enumerate(prs.slides):
            texts = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    texts.append(shape.text.strip())
            if texts:
                content = "\n".join(texts)
                title = texts[0][:100] if texts else f"幻灯片{i+1}"
                sections.append({"title": title, "content": content, "level": 1})
                full_text_parts.append(content)

        return ParsedDocument(text="\n\n".join(full_text_parts), sections=sections)

    @staticmethod
    def _parse_text(file_path: str) -> ParsedDocument:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return ParsedDocument(text=content)
