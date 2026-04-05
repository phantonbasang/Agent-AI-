"""
Module Embeddings
Tạo embeddings và xây dựng chỉ mục FAISS để truy xuất hiệu quả
"""

import os
import logging
import numpy as np
import faiss
from typing import List, Tuple
from sentence_transformers import SentenceTransformer
from src.config import EMBEDDING_MODEL_NAME, EMBEDDING_DIMENSION

logger = logging.getLogger(__name__)


class EmbeddingManager:
    """
    Quản lý tạo embeddings và các hoạt động chỉ mục FAISS
    """

    def __init__(self, model_name: str = EMBEDDING_MODEL_NAME):
        """
        Khởi tạo EmbeddingManager với mô hình SentenceTransformer

        Tham số:
            model_name: Tên của mô hình embedding (HuggingFace model ID)
        """
        self.model_name = model_name
        self.model = None
        self.index = None
        self.documents = None

    def load_model(self):
        """
        Tải mô hình SentenceTransformer để tạo embeddings

        Ngoại lệ:
            Exception: Nếu tải mô hình thất bại
        """
        try:
            logger.info(f"Đang tải mô hình embedding: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Mô hình tải thành công. Kích thước embedding: {self.model.get_sentence_embedding_dimension()}")
        except Exception as e:
            logger.error(f"Không tải được mô hình embedding: {str(e)}")
            raise

    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Tạo embeddings cho danh sách texts

        Tham số:
            texts: Danh sách các chuỗi văn bản để embedding

        Trả về:
            Mảng NumPy của embeddings (hình dạng: [len(texts), embedding_dim])

        Ngoại lệ:
            ValueError: Nếu mô hình chưa tải
        """
        if self.model is None:
            raise ValueError("Mô hình chưa tải. Gọi load_model() trước.")

        try:
            logger.info(f"Đang tạo embeddings cho {len(texts)} texts")
            embeddings = self.model.encode(texts, show_progress_bar=True)
            logger.info(f"Embeddings được tạo. Hình dạng: {embeddings.shape}")
            return embeddings
        except Exception as e:
            logger.error(f"Lỗi khi tạo embeddings: {str(e)}")
            raise

    def build_index(self, embeddings: np.ndarray) -> faiss.IndexFlatL2:
        """
        Xây dựng chỉ mục FAISS từ embeddings

        Tham số:
            embeddings: Mảng NumPy của embeddings

        Trả về:
            Đối tượng chỉ mục FAISS

        Ngoại lệ:
            ValueError: Nếu kích thước embedding không khớp với kỳ vọng
        """
        try:
            embedding_dim = embeddings.shape[1]

            if embedding_dim != EMBEDDING_DIMENSION:
                logger.warning(
                    f"Kích thước embedding {embedding_dim} không khớp với kỳ vọng {EMBEDDING_DIMENSION}"
                )

            logger.info(f"Xây dựng chỉ mục FAISS với {len(embeddings)} embeddings")

            # Sử dụng khoảng cách L2 cho tìm kiếm tương tự
            self.index = faiss.IndexFlatL2(embedding_dim)
            self.index.add(embeddings.astype(np.float32))

            logger.info(f"Chỉ mục FAISS được xây dựng thành công với {self.index.ntotal} vectors")
            return self.index

        except Exception as e:
            logger.error(f"Lỗi khi xây dựng chỉ mục FAISS: {str(e)}")
            raise

    def save_index(self, index_path: str):
        """
        Lưu chỉ mục FAISS vào đĩa

        Tham số:
            index_path: Đường dẫn để lưu file chỉ mục

        Ngoại lệ:
            ValueError: Nếu chỉ mục chưa được xây dựng
        """
        if self.index is None:
            raise ValueError("Chỉ mục chưa xây dựng. Gọi build_index() trước.")

        try:
            os.makedirs(os.path.dirname(index_path) or ".", exist_ok=True)
            logger.info(f"Đang lưu chỉ mục FAISS vào: {index_path}")
            faiss.write_index(self.index, index_path)
            logger.info("Chỉ mục được lưu thành công")
        except Exception as e:
            logger.error(f"Lỗi khi lưu chỉ mục: {str(e)}")
            raise

    def load_index(self, index_path: str) -> faiss.IndexFlatL2:
        """
        Tải chỉ mục FAISS từ đĩa

        Tham số:
            index_path: Đường dẫn để tải chỉ mục từ

        Trả về:
            Chỉ mục FAISS đã tải

        Ngoại lệ:
            FileNotFoundError: Nếu file chỉ mục không tồn tại
        """
        try:
            if not os.path.exists(index_path):
                raise FileNotFoundError(f"Không tìm thấy file chỉ mục: {index_path}")

            logger.info(f"Đang tải chỉ mục FAISS từ: {index_path}")
            self.index = faiss.read_index(index_path)
            logger.info(f"Chỉ mục được tải thành công với {self.index.ntotal} vectors")
            return self.index

        except Exception as e:
            logger.error(f"Lỗi khi tải chỉ mục: {str(e)}")
            raise

    def search(self, query_embedding: np.ndarray, k: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """
        Tìm kiếm trong chỉ mục FAISS bằng vector embedding

        Tham số:
            query_embedding: Vector embedding của câu hỏi
            k: Số lượng kết quả hàng đầu để trả về

        Trả về:
            Tuple của (distances, indices) từ tìm kiếm FAISS

        Ngoại lệ:
            ValueError: Nếu chỉ mục chưa được xây dựng
        """
        if self.index is None:
            raise ValueError("Chỉ mục chưa xây dựng. Gọi build_index() hoặc load_index() trước.")

        try:
            # Đảm bảo query là mảng 2D
            if query_embedding.ndim == 1:
                query_embedding = query_embedding.reshape(1, -1)

            distances, indices = self.index.search(query_embedding.astype(np.float32), k)
            logger.debug(f"Tìm kiếm hoàn tất. Tìm thấy {len(indices[0])} kết quả")
            return distances, indices

        except Exception as e:
            logger.error(f"Lỗi khi tìm kiếm chỉ mục: {str(e)}")
            raise

    def is_index_exist(self, index_path: str) -> bool:
        """
        Kiểm tra xem file chỉ mục FAISS có tồn tại không

        Tham số:
            index_path: Đường dẫn để kiểm tra

        Trả về:
            True nếu chỉ mục tồn tại, False ngược lại
        """
        return os.path.exists(index_path)
