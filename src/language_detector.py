"""
Module Phát Hiện Ngôn Ngữ
Xác định ngôn ngữ của câu hỏi (Tiếng Anh hoặc Tiếng Việt)
"""

import logging
import re
from typing import Literal

logger = logging.getLogger(__name__)


class LanguageDetector:
    """
    Phát hiện ngôn ngữ của câu hỏi
    """

    # Từ khóa tiếng Việt phổ biến
    VIETNAMESE_KEYWORDS = {
        'là', 'gì', 'cái', 'chiếc', 'được', 'để', 'với', 'từ', 'về',
        'những', 'các', 'nước', 'ở', 'vào', 'có', 'có phải', 'bệnh',
        'triệu chứng', 'nguyên nhân', 'cách', 'như thế nào', 'phòng ngừa',
        'điều trị', 'chữa', 'bác sĩ', 'viện', 'khám', 'thuốc', 'đau',
        'dấu hiệu', 'rủi ro', 'đặc điểm', 'phương pháp', 'hiểu', 'biết', 'dấu hiệu'
    }

    # Mẫu tiếng Việt (ký tự Unicode)
    VIETNAMESE_PATTERN = re.compile(r'[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]', re.IGNORECASE)

    @staticmethod
    def detect(text: str) -> Literal["en", "vi"]:
        """
        Phát hiện ngôn ngữ của text

        Tham số:
            text: Văn bản cần phát hiện

        Trả về:
            "en" cho tiếng Anh, "vi" cho tiếng Việt
        """
        if not text or len(text.strip()) == 0:
            return "en"  # Mặc định English nếu rỗng

        text_lower = text.lower()

        # Phương pháp 1: Kiểm tra ký tự có dấu tiếng Việt
        if LanguageDetector.VIETNAMESE_PATTERN.search(text):
            logger.info(f"Phát hiện: Tiếng Việt (có dấu)")
            return "vi"

        # Phương pháp 2: Kiểm tra từ khóa tiếng Việt
        words = re.findall(r'\b\w+\b', text_lower)
        vietnamese_word_count = sum(1 for word in words if word in LanguageDetector.VIETNAMESE_KEYWORDS)

        if vietnamese_word_count >= 2:  # Nếu có ít nhất 2 từ khóa Việt
            logger.info(f"Phát hiện: Tiếng Việt (từ khóa)")
            return "vi"

        # Mặc định: Tiếng Anh
        logger.info(f"Phát hiện: Tiếng Anh")
        return "en"
