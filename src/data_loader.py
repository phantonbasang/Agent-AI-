"""
Module Đọc Dữ Liệu
Đọc và xử lý dữ liệu Q&A y tế từ file CSV
"""

import pandas as pd
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class DataLoader:
    """
    Đọc và xử lý tập dữ liệu MedQuAD từ file CSV
    """

    def __init__(self, csv_file_path: str):
        """
        Khởi tạo DataLoader với đường dẫn file CSV

        Tham số:
            csv_file_path: Đường dẫn đến file CSV MedQuAD

        Ngoại lệ:
            FileNotFoundError: Nếu file CSV không tồn tại
        """
        self.csv_file_path = csv_file_path
        self.data = None

    def load(self) -> pd.DataFrame:
        """
        Tải dữ liệu CSV vào pandas DataFrame

        Trả về:
            DataFrame với các cột: question, answer, source, focus_area

        Ngoại lệ:
            FileNotFoundError: Nếu file CSV không tồn tại
            ValueError: Nếu định dạng CSV không hợp lệ
        """
        try:
            logger.info(f"Đang tải dữ liệu CSV từ: {self.csv_file_path}")
            self.data = pd.read_csv(self.csv_file_path)

            # Điền NaN bằng chuỗi trống
            self.data = self.data.fillna("")

            # Kiểm tra các cột bắt buộc
            required_columns = ["question", "answer", "source", "focus_area"]
            missing_columns = [col for col in required_columns if col not in self.data.columns]

            if missing_columns:
                raise ValueError(f"Thiếu các cột bắt buộc: {missing_columns}")

            # Ghi log thống kê
            logger.info(f"Đã tải thành công {len(self.data)} bản ghi")
            logger.info(f"Các cột: {list(self.data.columns)}")
            logger.info(f"Kích thước dữ liệu: {self.data.shape}")

            return self.data

        except FileNotFoundError:
            logger.error(f"Không tìm thấy file CSV: {self.csv_file_path}")
            raise
        except Exception as e:
            logger.error(f"Lỗi khi tải CSV: {str(e)}")
            raise

    def get_data(self) -> pd.DataFrame:
        """
        Lấy dữ liệu đã tải (tải nếu chưa tải)

        Trả về:
            DataFrame với dữ liệu Q&A
        """
        if self.data is None:
            self.load()
        return self.data

    def get_documents(self) -> List[Dict[str, str]]:
        """
        Chuyển đổi dữ liệu thành danh sách từ điển tài liệu

        Trả về:
            Danh sách tài liệu với cấu trúc:
            {
                "question": str,
                "answer": str,
                "source": str,
                "focus_area": str,
                "combined_text": str (cho embedding)
            }
        """
        if self.data is None:
            self.load()

        documents = []
        for idx, row in self.data.iterrows():
            doc = {
                "question": str(row["question"]),
                "answer": str(row["answer"]),
                "source": str(row["source"]),
                "focus_area": str(row["focus_area"]),
                # Văn bản kết hợp để embedding (câu hỏi + câu trả lời)
                "combined_text": f"Câu hỏi: {str(row['question'])}\nCâu trả lời: {str(row['answer'])}",
            }
            documents.append(doc)

        logger.info(f"Đã chuyển đổi {len(documents)} bản ghi thành tài liệu")
        return documents

    def get_statistics(self) -> Dict:
        """
        Lấy thống kê cơ bản về tập dữ liệu

        Trả về:
            Từ điển với các thống kê về tập dữ liệu
        """
        if self.data is None:
            self.load()

        stats = {
            "total_records": len(self.data),
            "columns": list(self.data.columns),
            "unique_sources": self.data["source"].nunique(),
            "unique_focus_areas": self.data["focus_area"].nunique(),
            "avg_answer_length": self.data["answer"].str.len().mean(),
        }

        return stats
