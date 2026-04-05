"""
Module Cấu Hình cho RAG Healthcare Assistant
Tải các biến môi trường và cung cấp cấu hình mặc định
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Tải biến môi trường từ file .env
load_dotenv()

# Thư mục gốc của dự án
PROJECT_ROOT = Path(__file__).parent.parent

# Cấu hình Ollama
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma2:2b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Cấu hình Tìm Kiếm
RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", 10))
RERANKING_TOP_K = int(os.getenv("RERANKING_TOP_K", 3))

# Đường Dẫn File
CSV_FILE_PATH = os.getenv("CSV_FILE_PATH", "medquad.csv")
FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "data/faiss_index.bin")
FAISS_VIETNAMESE_INDEX_PATH = os.getenv("FAISS_VIETNAMESE_INDEX_PATH", "data/faiss_index_vietnamese.bin")
EMBEDDING_MODEL_PATH = os.getenv("EMBEDDING_MODEL_PATH", "data/embedding_model")

# Cấu hình Embedding
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2")
RERANKER_MODEL_NAME = os.getenv("RERANKER_MODEL_NAME", "cross-encoder/ms-marco-MiniLM-L-6-v2")

# Cấu hình Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Kích Thước Embedding (cho all-MiniLM-L6-v2: 384 chiều)
EMBEDDING_DIMENSION = 384

# Kiểm tra các đường dẫn quan trọng
if not os.path.exists(CSV_FILE_PATH):
    print(f"Cảnh báo: File CSV không tìm thấy tại {CSV_FILE_PATH}")
