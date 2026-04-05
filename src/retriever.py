"""
Module Truy Xuất
Xử lý truy xuất và xếp hạng lại các tài liệu liên quan
"""

import logging
import numpy as np
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer, CrossEncoder
from src.embeddings import EmbeddingManager
from src.config import RERANKER_MODEL_NAME

logger = logging.getLogger(__name__)


class Retriever:
    """
    Truy xuất và xếp hạng lại các tài liệu liên quan dựa trên truy vấn
    """

    def __init__(
        self,
        embedding_manager: EmbeddingManager,
        documents: List[Dict[str, str]],
        reranker_model_name: str = RERANKER_MODEL_NAME,
    ):
        """
        Khởi tạo Retriever với trình quản lý embedding và tài liệu

        Tham số:
            embedding_manager: Phiên bản EmbeddingManager với chỉ mục tải
            documents: Danh sách từ điển tài liệu
            reranker_model_name: Tên của mô hình xếp hạng lại
        """
        self.embedding_manager = embedding_manager
        self.documents = documents
        self.reranker_model_name = reranker_model_name
        self.cross_encoder = None

    def load_reranker(self):
        """
        Tải mô hình CrossEncoder để xếp hạng lại
        """
        try:
            logger.info(f"Đang tải mô hình xếp hạng lại: {self.reranker_model_name}")
            self.cross_encoder = CrossEncoder(self.reranker_model_name)
            logger.info("Mô hình xếp hạng lại được tải thành công")
        except Exception as e:
            logger.error(f"Không tải được mô hình xếp hạng lại: {str(e)}")
            raise

    def retrieve(self, query: str, top_k: int = 10) -> List[Dict[str, any]]:
        """
        Truy xuất các tài liệu top-k bằng độ tương tự ngữ nghĩa

        Tham số:
            query: Văn bản truy vấn
            top_k: Số lượng kết quả hàng đầu để truy xuất

        Trả về:
            Danh sách các từ điển chứa các tài liệu truy xuất với khoảng cách
        """
        try:
            # Tạo embedding cho truy vấn
            logger.info(f"Đang truy xuất {top_k} tài liệu hàng đầu cho truy vấn: {query[:50]}...")
            query_embedding = self.embedding_manager.model.encode(query)

            # Tìm kiếm trong chỉ mục FAISS
            distances, indices = self.embedding_manager.search(query_embedding, k=top_k)

            # Chuẩn bị kết quả
            results = []
            for distance, idx in zip(distances[0], indices[0]):
                if idx < len(self.documents):
                    doc = self.documents[idx].copy()
                    doc["distance"] = float(distance)
                    doc["index"] = int(idx)
                    results.append(doc)

            logger.info(f"Đã truy xuất {len(results)} tài liệu")
            return results

        except Exception as e:
            logger.error(f"Lỗi khi truy xuất: {str(e)}")
            raise

    def rerank(self, query: str, documents: List[Dict[str, str]], top_k: int = 3) -> List[Dict[str, any]]:
        """
        Xếp hạng lại các tài liệu bằng CrossEncoder để tìm các tài liệu có liên quan nhất

        Tham số:
            query: Văn bản truy vấn
            documents: Danh sách các tài liệu để xếp hạng lại
            top_k: Số lượng tài liệu được xếp hạng lại hàng đầu để trả về

        Trả về:
            Danh sách top-k tài liệu được xếp hạng lại với điểm số
        """
        if self.cross_encoder is None:
            logger.warning("Bộ xếp hạng lại chưa tải, đang tải ngay bây giờ...")
            self.load_reranker()

        try:
            logger.info(f"Đang xếp hạng lại {len(documents)} tài liệu...")

            # Chuẩn bị các cặp (truy vấn, câu trả lời/văn bản) để xếp hạng lại
            pairs = []

            for doc in documents:
                # Đảm bảo answer_text là string
                answer_text = str(doc.get("answer", ""))
                query_str = str(query)
                pairs.append([query_str, answer_text])

            # Lấy điểm số xếp hạng lại
            scores = self.cross_encoder.predict(pairs)

            # Thêm điểm số vào tài liệu
            for i, doc in enumerate(documents):
                doc["rerank_score"] = float(scores[i])

            # Sắp xếp theo điểm xếp hạng lại (cao hơn là tốt hơn)
            reranked = sorted(documents, key=lambda x: x["rerank_score"], reverse=True)

            # Lọc: Chỉ giữ documents có score cao (> -0.5)
            min_score_threshold = -0.5
            filtered_results = [doc for doc in reranked if doc["rerank_score"] > min_score_threshold]

            # Nếu không có documents nào vượt qua threshold, trả về top-k ban đầu
            if not filtered_results:
                logger.warning(f"Không có tài liệu nào vượt qua threshold {min_score_threshold}, dùng top-k theo score")
                final_results = reranked[:top_k]
            else:
                # Trả về top-k từ filtered results
                final_results = filtered_results[:top_k]
            
            logger.info(f"Xếp hạng lại hoàn tất. Chọn {len(final_results)} tài liệu hàng đầu")

            return final_results

        except Exception as e:
            logger.error(f"Lỗi khi xếp hạng lại: {str(e)}")
            raise

    def retrieve_and_rerank(
        self, query: str, retrieval_top_k: int = 10, reranking_top_k: int = 3
    ) -> List[Dict[str, any]]:
        """
        Thực hiện pipeline truy xuất và xếp hạng lại hoàn chỉnh

        Tham số:
            query: Truy vấn của người dùng
            retrieval_top_k: Số lượng tài liệu để truy xuất ban đầu
            reranking_top_k: Số lượng tài liệu hàng đầu sau khi xếp hạng lại

        Trả về:
            Danh sách tài liệu hàng đầu cuối cùng sẵn sàng cho ngữ cảnh LLM
        """
        try:
            # Bước 1: Truy xuất top-k tài liệu
            retrieved = self.retrieve(query, top_k=retrieval_top_k)

            if not retrieved:
                logger.warning("Không truy xuất được tài liệu nào")
                return []

            # Bước 2: Xếp hạng lại các tài liệu được truy xuất
            reranked = self.rerank(query, retrieved, top_k=reranking_top_k)

            logger.info(f"Truy xuất và xếp hạng lại hoàn tât. Kết quả cuối cùng: {len(reranked)} tài liệu")
            return reranked

        except Exception as e:
            logger.error(f"Lỗi trong retrieve_and_rerank: {str(e)}")
            raise

    def format_context(self, documents: List[Dict[str, str]], max_length: int = 3000) -> str:
        """
        Định dạng các tài liệu được truy xuất dưới dạng chuỗi ngữ cảnh cho LLM

        Tham số:
            documents: Danh sách các tài liệu được truy xuất
            max_length: Độ dài ngữ cảnh tối đa

        Trả về:
            Chuỗi ngữ cảnh được định dạng
        """
        context_parts = []

        for i, doc in enumerate(documents, 1):
            # Đảm bảo tất cả fields là string
            answer = str(doc.get("answer", ""))
            source = str(doc.get("source", "Unknown"))
            focus_area = str(doc.get("focus_area", ""))

            # Cắt ngắn nếu quá dài
            if len(documents) > 0 and len(answer) > max_length // len(documents):
                answer = answer[: max_length // len(documents) - 3] + "..."

            context_parts.append(
                f"[Tài liệu {i}]\n"
                f"Câu trả lời: {answer}\n"
                f"Nguồn: {source} | Lĩnh vực tập trung: {focus_area}\n"
            )

        context = "\n".join(context_parts)

        if len(context) > max_length:
            context = context[:max_length] + "..."

        return context
