"""
Module Tải Dữ Liệu Tiếng Việt
Tải và xử lý dataset tiếng Việt từ Hugging Face
"""

import logging
from typing import List, Dict
from datasets import load_dataset
import pandas as pd

logger = logging.getLogger(__name__)


class VietnameseDataLoader:
    """
    Tải dữ liệu y tế tiếng Việt từ hungnm/vietnamese-medical-qa
    """

    def __init__(self):
        """
        Khởi tạo Vietnamese Data Loader
        """
        self.data = None
        self.documents = []

    def load(self) -> List[Dict[str, str]]:
        """
        Tải dataset tiếng Việt từ Hugging Face

        Trả về:
            Danh sách các tài liệu với cấu trúc: {question, answer, combined_text}
        """
        try:
            logger.info("Đang tải dataset tiếng Việt từ Hugging Face...")
            ds = load_dataset("hungnm/vietnamese-medical-qa")
            
            # Chuyển đổi sang DataFrame
            self.data = pd.DataFrame(ds['train'])
            logger.info(f"Đã tải {len(self.data)} câu hỏi tiếng Việt")
            
            # Xử lý dữ liệu
            self.data = self.data.fillna("")
            
            # Tạo tài liệu
            self.documents = self.get_documents()
            logger.info(f"Đã tạo {len(self.documents)} tài liệu tiếng Việt")
            
            return self.documents
            
        except Exception as e:
            logger.error(f"Lỗi khi tải dataset tiếng Việt: {str(e)}")
            raise

    def get_documents(self) -> List[Dict[str, str]]:
        """
        Lấy danh sách các tài liệu từ dữ liệu đã tải

        Trả về:
            Danh sách các tài liệu được xử lý
        """
        if self.data is None:
            return []

        documents = []
        for _, row in self.data.iterrows():
            question = str(row.get("question", ""))
            answer = str(row.get("answer", ""))
            
            # Tạo combined_text cho embedding
            combined_text = f"{question} {answer}"
            
            doc = {
                "question": question,
                "answer": answer,
                "source": "Vietnamese Medical QA (HuggingFace)",  # Đánh dấu nguồn
                "focus_area": "Medical",
                "combined_text": combined_text
            }
            documents.append(doc)

        return documents

    def get_size(self) -> int:
        """
        Lấy số lượng tài liệu

        Trả về:
            Số lượng tài liệu tiếng Việt
        """
        return len(self.documents) if self.documents else 0
