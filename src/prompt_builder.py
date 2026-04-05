"""
Module Xây Dựng Prompt
Xây dựng prompt cho LLM Q&A y tế với context được truy xuất
"""

import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class PromptBuilder:
    """
    Xây dựng prompt cho LLM Q&A y tế với context được truy xuất
    """

    SYSTEM_PROMPT = """Bạn là một trợ lý y tế hữu ích được hỗ trợ bởi một cơ sở kiến thức Q&A chăm sóc sức khỏe.
Nhiệm vụ của bạn là trả lời các câu hỏi y tế dựa trên ngữ cảnh được cung cấp.

Hướng dẫn:
1. Trả lời dựa trên ngữ cảnh được cung cấp từ các nguồn y tế
2. Nếu ngữ cảnh chứa thông tin liên quan, hãy sử dụng nó để trả lời
3. Nếu không chắc chắn, hãy nêu rõ rằng bạn không có đủ thông tin
4. Luôn đề cập đến các nguồn cho câu trả lời của bạn
5. Hãy rõ ràng và chuyên nghiệp trong các giải thích y tế của bạn
6. Không tạo ra thông tin y tế không có trong ngữ cảnh"""

    def __init__(self, system_prompt: str = None):
        """
        Khởi tạo PromptBuilder

        Tham số:
            system_prompt: Prompt hệ thống tùy chỉnh (sử dụng mặc định nếu None)
        """
        self.system_prompt = system_prompt or self.SYSTEM_PROMPT

    def build_prompt(
        self, query: str, context: str, include_system: bool = True
    ) -> str:
        """
        Xây dựng prompt hoàn chỉnh với ngữ cảnh và câu hỏi

        Tham số:
            query: Câu hỏi y tế của người dùng
            context: Các tài liệu ngữ cảnh được truy xuất và định dạng
            include_system: Có bao gồm prompt hệ thống hay không

        Trả về:
            Prompt được định dạng hoàn chỉnh cho LLM
        """
        prompt_parts = []

        if include_system:
            prompt_parts.append(self.system_prompt)
            prompt_parts.append("\n" + "="*50 + "\n")

        prompt_parts.append("NGỮ CẢNH TỪ CƠ SỞ KIẾN THỨC:")
        prompt_parts.append("-" * 30)
        prompt_parts.append(context)
        prompt_parts.append("\n" + "="*50 + "\n")

        prompt_parts.append("CÂU HỎI CỦA NGƯỜI DÙNG:")
        prompt_parts.append(f"{query}")
        prompt_parts.append("\n" + "="*50 + "\n")
        prompt_parts.append("CÂU TRẢ LỜI:")

        complete_prompt = "\n".join(prompt_parts)
        logger.debug(f"Prompt được xây dựng. Độ dài: {len(complete_prompt)} ký tự")

        return complete_prompt

    def build_minimal_prompt(self, query: str, context: str) -> str:
        """
        Xây dựng prompt tối thiểu mà không có hướng dẫn hệ thống (để suy luận nhanh hơn)

        Tham số:
            query: Truy vấn của người dùng
            context: Ngữ cảnh được truy xuất

        Trả về:
            Prompt tối thiểu
        """
        prompt = f"""Ngữ cảnh:
{context}

Câu hỏi: {query}

Câu trả lời:"""
        return prompt

    def build_qa_format_prompt(
        self, query: str, documents: List[Dict[str, str]]
    ) -> tuple:
        """
        Xây dựng prompt sử dụng định dạng câu hỏi-trả lời từ các tài liệu được truy xuất

        Tham số:
            query: Truy vấn của người dùng
            documents: Danh sách các tài liệu được truy xuất

        Trả về:
            Tuple của (formatted_context, complete_prompt)
        """
        context_parts = []

        for i, doc in enumerate(documents, 1):
            question = str(doc.get("question", ""))
            answer = str(doc.get("answer", ""))
            source = str(doc.get("source", "Unknown"))

            context_parts.append(
                f"Ví dụ {i}:\n"
                f"C: {question}\n"
                f"T: {answer}\n"
                f"[Nguồn: {source}]\n"
            )

        formatted_context = "\n".join(context_parts)

        prompt = f"""Dựa trên các ví dụ Q&A y tế sau, hãy trả lời câu hỏi của người dùng.

{formatted_context}

Bây giờ, hãy trả lời câu hỏi này dựa trên ngữ cảnh trên:

Câu hỏi: {query}
Câu trả lời:"""

        return formatted_context, prompt

    def format_sources(self, documents: List[Dict[str, str]]) -> str:
        """
        Định dạng thông tin nguồn từ các tài liệu được truy xuất

        Tham số:
            documents: Danh sách các tài liệu được truy xuất

        Trả về:
            Chuỗi nguồn được định dạng
        """
        sources = set()

        for doc in documents:
            source = str(doc.get("source", "Unknown"))
            focus_area = str(doc.get("focus_area", ""))

            if focus_area and focus_area != "":
                sources.add(f"{source} ({focus_area})")
            else:
                sources.add(source)

        if not sources:
            return "Nguồn không xác định"

        return "Nguồn:\n" + "\n".join(f"- {s}" for s in sorted(sources))

    def truncate_context(self, context: str, max_length: int = 2000) -> str:
        """
        Cắt ngắn ngữ cảnh nếu nó vượt quá độ dài tối đa

        Tham số:
            context: Chuỗi ngữ cảnh
            max_length: Độ dài tối đa

        Trả về:
            Ngữ cảnh được cắt ngắn
        """
        if len(context) > max_length:
            logger.warning(
                f"Độ dài ngữ cảnh {len(context)} vượt quá tối đa {max_length}, đang cắt ngắn..."
            )
            return context[:max_length] + "\n[Ngữ cảnh bị cắt ngắn...]"

        return context
