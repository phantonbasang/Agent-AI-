"""
Module Chính - Trợ Lý RAG Healthcare
Điểm vào cho pipeline RAG
"""

import logging
import sys
import os
from pathlib import Path
from typing import Dict, Literal

# Thêm thư mục cha vào đường dẫn cho imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import (
    CSV_FILE_PATH,
    FAISS_INDEX_PATH,
    FAISS_VIETNAMESE_INDEX_PATH,
    RETRIEVAL_TOP_K,
    RERANKING_TOP_K,
    LOG_LEVEL,
)
from src.data_loader import DataLoader
from src.vietnamese_data_loader import VietnameseDataLoader
from src.embeddings import EmbeddingManager
from src.retriever import Retriever
from src.llm import OllamaLLM
from src.prompt_builder import PromptBuilder
from src.language_detector import LanguageDetector

# Cấu hình logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class RAGHealthcareAssistant:
    """
    Pipeline Trợ Lý RAG Healthcare Đa Ngôn Ngữ
    Hỗ trợ cả Tiếng Anh (MedQuAD) và Tiếng Việt (Vietnamese Medical QA)
    """

    def __init__(
        self,
        csv_path: str = CSV_FILE_PATH,
        index_path: str = FAISS_INDEX_PATH,
        vietnamese_index_path: str = FAISS_VIETNAMESE_INDEX_PATH,
    ):
        """
        Khởi tạo RAG Healthcare Assistant đa ngôn ngữ

        Tham số:
            csv_path: Đường dẫn tới file CSV MedQuAD (English)
            index_path: Đường dẫn để lưu/tải chỉ mục FAISS English
            vietnamese_index_path: Đường dẫn để lưu/tải chỉ mục FAISS Vietnamese

        Ngoại lệ:
            Exception: Nếu khởi tạo thất bại
        """
        logger.info("Đang khởi tạo RAG Healthcare Assistant đa ngôn ngữ...")

        self.csv_path = csv_path
        self.index_path = index_path
        self.vietnamese_index_path = vietnamese_index_path

        # Khởi tạo các thành phần cho English
        self.data_loader = None
        self.documents_en = None

        # Khởi tạo các thành phần cho Vietnamese
        self.vietnamese_data_loader = None
        self.documents_vi = None

        # Shared components
        self.embedding_manager = None
        self.retriever_en = None
        self.retriever_vi = None
        self.llm = None
        self.prompt_builder = None
        self.language_detector = LanguageDetector()

    def setup(self):
        """
        Thiết lập pipeline RAG đa ngôn ngữ (tải dữ liệu, embeddings, xây dựng chỉ mục)

        Ngoại lệ:
            Exception: Nếu thiết lập thất bại
        """
        try:
            logger.info("=" * 60)
            logger.info("GIAI ĐOẠN THIẾT LẬP: RAG Healthcare Assistant Đa Ngôn Ngữ")
            logger.info("=" * 60)

            # ===== ENGLISH DATASET =====
            logger.info("\n[ENGLISH] Đang tải dữ liệu MedQuAD...")
            self.data_loader = DataLoader(self.csv_path)
            self.data_loader.load()
            stats = self.data_loader.get_statistics()
            logger.info(f"[ENGLISH] Đã tải {stats['total_records']} cặp Q&A")
            self.documents_en = self.data_loader.get_documents()

            # ===== VIETNAMESE DATASET =====
            logger.info("\n[VIETNAMESE] Đang tải dữ liệu Vietnamese Medical QA...")
            self.vietnamese_data_loader = VietnameseDataLoader()
            self.documents_vi = self.vietnamese_data_loader.load()
            logger.info(f"[VIETNAMESE] Đã tải {len(self.documents_vi)} cặp Q&A")

            # ===== EMBEDDING MANAGER =====
            logger.info("\n[EMBEDDING] Đang tải mô hình embedding...")
            self.embedding_manager = EmbeddingManager()
            self.embedding_manager.load_model()

            # ===== ENGLISH INDEX =====
            logger.info("\n[ENGLISH INDEX] Xử lý chỉ mục FAISS English...")
            if self.embedding_manager.is_index_exist(self.index_path):
                logger.info("[ENGLISH INDEX] Đang tải chỉ mục FAISS hiện có...")
                self.embedding_manager.load_index(self.index_path)
            else:
                logger.info("[ENGLISH INDEX] Đang tạo chỉ mục FAISS mới...")
                texts_en = [doc["combined_text"] for doc in self.documents_en]
                embeddings_en = self.embedding_manager.create_embeddings(texts_en)
                self.embedding_manager.build_index(embeddings_en)
                self.embedding_manager.save_index(self.index_path)
            
            # Lưu English embedding manager
            embedding_manager_en = self.embedding_manager

            # ===== VIETNAMESE INDEX =====
            logger.info("\n[VIETNAMESE INDEX] Xử lý chỉ mục FAISS Vietnamese...")
            self.embedding_manager = EmbeddingManager()  # Tạo instance mới cho Vietnamese
            self.embedding_manager.load_model()
            
            if self.embedding_manager.is_index_exist(self.vietnamese_index_path):
                logger.info("[VIETNAMESE INDEX] Đang tải chỉ mục FAISS Vietnamese hiện có...")
                self.embedding_manager.load_index(self.vietnamese_index_path)
            else:
                logger.info("[VIETNAMESE INDEX] Đang tạo chỉ mục FAISS Vietnamese mới...")
                texts_vi = [doc["combined_text"] for doc in self.documents_vi]
                embeddings_vi = self.embedding_manager.create_embeddings(texts_vi)
                self.embedding_manager.build_index(embeddings_vi)
                self.embedding_manager.save_index(self.vietnamese_index_path)
            
            # Lưu Vietnamese embedding manager
            embedding_manager_vi = self.embedding_manager

            # ===== RETRIEVERS =====
            logger.info("\n[RETRIEVERS] Đang khởi tạo bộ truy xuất...")
            self.retriever_en = Retriever(embedding_manager_en, self.documents_en)
            self.retriever_en.load_reranker()
            
            self.retriever_vi = Retriever(embedding_manager_vi, self.documents_vi)
            self.retriever_vi.load_reranker()
            logger.info("[RETRIEVERS] Bộ truy xuất khởi tạo thành công")

            # ===== LLM =====
            logger.info("\n[LLM] Đang khởi tạo Ollama LLM...")
            self.llm = OllamaLLM()

            if not self.llm.check_connection():
                raise ConnectionError(
                    "Không kết nối được với Ollama. "
                    "Đảm bảo Ollama đang chạy bằng: ollama serve"
                )

            if not self.llm.check_model_available():
                raise RuntimeError(f"Mô hình {self.llm.model_name} không khả dụng trong Ollama")

            # ===== PROMPT BUILDER =====
            self.prompt_builder = PromptBuilder()

            logger.info("=" * 60)
            logger.info(" Thiết lập RAG Healthcare Assistant đa ngôn ngữ THÀNH CÔNG!")
            logger.info("=" * 60)
            logger.info(f"   • English: {len(self.documents_en)} tài liệu")
            logger.info(f"   • Vietnamese: {len(self.documents_vi)} tài liệu")
            logger.info("=" * 60)

        except Exception as e:
            logger.error(f"Thiết lập thất bại: {str(e)}")
            raise

    def answer_question(
        self,
        query: str,
        retrieval_k: int = RETRIEVAL_TOP_K,
        reranking_k: int = RERANKING_TOP_K,
        verbose: bool = False,
    ) -> Dict:
        """
        Trả lời câu hỏi y tế bằng pipeline RAG (tự động phát hiện ngôn ngữ)

        Tham số:
            query: Câu hỏi y tế
            retrieval_k: Số lượng tài liệu để truy xuất
            reranking_k: Số lượng tài liệu sau khi xếp hạng lại
            verbose: In các bước trung gian

        Trả về:
            Từ điển với câu trả lời và metadata
        """
        try:
            logger.info(f"\nĐang xử lý truy vấn: {query}")

            # ===== LANGUAGE DETECTION =====
            detected_language = self.language_detector.detect(query)
            logger.info(f"Ngôn ngữ phát hiện: {detected_language.upper()}")

            # Chọn retriever phù hợp
            if detected_language == "vi":
                retriever = self.retriever_vi
                language_label = "VIETNAMESE"
            else:
                retriever = self.retriever_en
                language_label = "ENGLISH"

            if verbose:
                print(f"\n[Ngôn Ngữ] Phát hiện: {language_label}")
                print("[Truy Xuất] Đang tìm kiếm cơ sở kiến thức...")

            # ===== RETRIEVAL & RERANKING =====
            retrieved_docs = retriever.retrieve_and_rerank(
                query, retrieval_top_k=retrieval_k, reranking_top_k=reranking_k
            )

            if not retrieved_docs:
                logger.warning("Không tìm thấy tài liệu liên quan")
                if detected_language == "vi":
                    msg = "Tôi không tìm thấy thông tin liên quan trong cơ sở kiến thức để trả lời câu hỏi của bạn."
                else:
                    msg = "I could not find relevant information in the knowledge base to answer your question."
                return {
                    "answer": msg,
                    "sources": [],
                    "status": "no_documents_found",
                    "language": detected_language,
                }

            if verbose:
                print(f"[Truy Xuất] Đã tìm thấy {len(retrieved_docs)} tài liệu liên quan")

            # ===== FORMAT CONTEXT =====
            context = retriever.format_context(retrieved_docs)

            # ===== BUILD PROMPT =====
            if verbose:
                print("[Prompt] Đang xây dựng prompt với ngữ cảnh...")

            prompt = self.prompt_builder.build_prompt(query, context)

            # ===== GENERATE ANSWER =====
            if verbose:
                print(f"[LLM] Đang tạo câu trả lời với {self.llm.model_name}...")

            answer = self.llm.generate(prompt, temperature=0.7, max_tokens=500)

            if not answer:
                logger.error("LLM không tạo được phản hồi")
                if detected_language == "vi":
                    msg = "Xin lỗi, tôi không tạo được câu trả lời. Vui lòng thử lại."
                else:
                    msg = "Sorry, I couldn't generate a response. Please try again."
                return {
                    "answer": msg,
                    "sources": [],
                    "status": "generation_failed",
                    "language": detected_language,
                }

            # ===== FORMAT SOURCES =====
            sources_text = self.prompt_builder.format_sources(retrieved_docs)

            return {
                "query": query,
                "answer": answer,
                "sources": [
                    {
                        "question": str(doc.get("question", "")),
                        "source": str(doc.get("source", "Unknown")),
                        "focus_area": str(doc.get("focus_area", "")),
                        "score": float(doc.get("rerank_score", 0))
                        if isinstance(doc.get("rerank_score"), (int, float))
                        else 0.0,
                    }
                    for doc in retrieved_docs
                ],
                "sources_text": str(sources_text) if sources_text else "",
                "retrieved_count": len(retrieved_docs),
                "language": detected_language,
                "status": "success",
            }

        except Exception as e:
            logger.error(f"Lỗi khi trả lời câu hỏi: {str(e)}")
            return {
                "answer": f"Lỗi: {str(e)}",
                "sources": [],
                "status": "error",
            }


def print_result(result: Dict):
    """
    In kết quả đẹp mắt

    Tham số:
        result: Từ điển kết quả từ answer_question
    """
    print("\n" + "=" * 70)
    
    if result.get("language") == "vi":
        print("CÂU TRẢ LỜI (Tiếng Việt):")
    else:
        print("ANSWER (English):")
    
    print("-" * 70)
    print(result["answer"])
    print("-" * 70)

    if result.get("sources_text"):
        print("\n" + result["sources_text"])

    if result.get("retrieved_count"):
        print(f"\nCác tài liệu được sử dụng: {result['retrieved_count']}")

    print("=" * 70)


def main():
    """
    Điểm vào chính - Vòng lặp Q&A tương tác (đa ngôn ngữ)
    """
    try:
        # Khởi tạo và thiết lập
        assistant = RAGHealthcareAssistant()
        assistant.setup()

        # Vòng lặp tương tác
        print("\n" + "=" * 70)
        print("RAG Healthcare Assistant - Chế Độ Tương Tác (Đa Ngôn Ngữ)")
        print("=" * 70)
        print("Hỏi câu hỏi bằng Tiếng Anh hoặc Tiếng Việt (gõ 'quit' để thoát)")
        print("=" * 70)

        while True:
            try:
                query = input("\nCâu hỏi của bạn: ").strip()

                if not query:
                    print("Vui lòng nhập một câu hỏi.")
                    continue

                if query.lower() in ["quit", "exit", "bye", "thoát"]:
                    print("Cảm ơn bạn đã sử dụng RAG Healthcare Assistant. Tạm biệt!")
                    break

                # Trả lời câu hỏi
                result = assistant.answer_question(query, verbose=True)
                print_result(result)

            except KeyboardInterrupt:
                print("\n\nĐang thoát...")
                break
            except Exception as e:
                logger.error(f"Lỗi khi xử lý câu hỏi: {str(e)}")
                print(f"Lỗi: {str(e)}")

    except Exception as e:
        logger.error(f"Lỗi nghiêm trọng: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()
