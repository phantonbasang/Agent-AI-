# RAG Healthcare Assistant

Retrieval-Augmented Generation (RAG) system cho lĩnh vực y tế, sử dụng embeddings từ SentenceTransformer, vector database FAISS, và local LLM (gemma:2b) qua Ollama.

## Tổng quan

Dự án này xây dựng một hệ thống Q&A y tế sử dụng:
- **Dataset**: MedQuAD (~47k Q&A cặp từ các nguồn y tế)
- **Embeddings**: SentenceTransformer (all-MiniLM-L6-v2)
- **Vector DB**: FAISS (tìm kiếm ngữ nghĩa siêu nhanh)
- **Reranking**: CrossEncoder (ms-marco-MiniLM-L-6-v2)
- **LLM**: gemma:2b qua Ollama (chạy locally, không cần API)

### Luồng xử lý

```
Câu hỏi người dùng
        ↓
Tạo embedding cho câu hỏi
        ↓
Tìm kiếm top-10 documents trong FAISS
        ↓
Rerank bằng CrossEncoder → lấy top-3
        ↓
Xây dựng prompt với context
        ↓
Gửi prompt đến gemma:2b (Ollama)
        ↓
Trả về câu trả lời + sources
```

## Cấu trúc thư mục

```
rag-healthcare-assistant/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── main.py               # Entry point (RAG pipeline + interactive CLI)
│   ├── config.py             # Configuration and environment variables
│   ├── data_loader.py        # CSV data loading and processing
│   ├── embeddings.py         # Embedding creation and FAISS index management
│   ├── retriever.py          # Document retrieval and reranking
│   ├── llm.py                # Ollama LLM integration
│   └── prompt_builder.py     # Prompt construction
├── data/
│   ├── medquad.csv          # Input: Medical Q&A dataset (~22 MB)
│   └── faiss_index.bin      # Output: Vector index (created automatically)
├── models/                   # Pretrained models cache
├── requirements.txt          # Python dependencies
├── .env                      # Configuration (copy from .env.example)
├── .env.example              # Configuration template
└── README.md                 # This file
```

## Yêu cầu hệ thống

- **Python**: 3.10.11+
- **RAM**: Tối thiểu 8 GB (khuyến nghị 16 GB)
- **Ollama**: Đã cài đặt với gemma:2b (xem hướng dẫn dưới)
- **OS**: Windows, macOS, or Linux

## Cài đặt

### 1. Chuẩn bị Ollama

Ollama cho phép chạy LLM locally mà không cần API keys hoặc internet.

#### Windows/macOS:
```bash
# Tải và cài đặt Ollama từ https://ollama.ai
# Sau khi cài đặt, mở terminal và chạy:
ollama pull gemma:2b
```

#### Linux:
```bash
# Cài đặt Ollama
curl https://ollama.ai/install.sh | sh

# Download model
ollama pull gemma:2b

# Khởi chạy service
ollama serve
```

**Xác minh gemma:2b đã sẵn sàng:**
```bash
ollama list
# Bạn sẽ thấy:
# gemma:2b          1.6 GB   2 hours ago   1234567890
```

Ollama mặc định lắng nghe tại `http://localhost:11434`

### 2. Chuẩn bị Python Environment

```bash
# Tạo virtual environment
python -m venv venv

# Kích hoạt virtual environment
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### 3. Cài đặt Dependencies

```bash
# Cập nhật pip
pip install --upgrade pip

# Cài đặt requirements
pip install -r requirements.txt
```

**Lưu ý**: First time setup có thể mất 5-10 phút để download embedding/reranking models (~500 MB).

### 4. Dữ liệu

Đảm bảo file `medquad.csv` nằm ở thư mục gốc của dự án:
```
rag-healthcare-assistant/
└── medquad.csv (22 MB, 47k Q&A pairs)
```

Nếu chưa có, tải từ: [Kaggle - Healthcare NLP dataset (JohnM)](https://www.kaggle.com/datasets/johnmwaters/healthcare-nlp)

### 5. Configuration

Sao chép `.env.example` thành `.env`:
```bash
cp .env.example .env
```

Điều chỉnh các giá trị nếu cần (default đã phù hợp với hầu hết trường hợp):
- `OLLAMA_MODEL`: Model name (default: gemma:2b)
- `OLLAMA_BASE_URL`: Ollama API endpoint (default: http://localhost:11434)
- `RETRIEVAL_TOP_K`: Documents để retrieve (default: 10)
- `RERANKING_TOP_K`: Documents cuối cùng (default: 3)

## Sử dụng

### Cách 1: Interactive CLI

```bash
# Bắt đầu Ollama service (nếu chưa chạy)
ollama serve

# Trong terminal khác, kích hoạt venv rồi chạy:
python src/main.py
```

Sau khi setup hoàn tất, sẽ thấy prompt:
```
Your question: 
```

Ví dụ câu hỏi:
```
Your question: What is glaucoma and how is it treated?

[Retrieval] Searching knowledge base...
[Retrieval] Found 3 relevant documents
[Prompt] Building prompt with context...
[LLM] Generating answer with gemma:2b...

======================================================================
ANSWER:
----------------------------------------------------------------------
Glaucoma is a group of diseases that damage the optic nerve. It's 
treated with medications (eye drops or pills) and sometimes laser surgery...
----------------------------------------------------------------------

Sources:
- NIHSeniorHealth (Glaucoma)

Documents used: 3
======================================================================
```

Nhập `quit` để thoát.

### Cách 2: Programmatic Usage

```python
from src.main import RAGHealthcareAssistant

# Initialize
assistant = RAGHealthcareAssistant()
assistant.setup()

# Ask question
result = assistant.answer_question(
    "What are the symptoms of diabetes?",
    retrieval_k=10,
    reranking_k=3
)

print(result['answer'])
print(result['sources_text'])
```

## Architecture Details

### data_loader.py
- Đọc file CSV MedQuAD
- Chuẩn bị documents để embedding (kết hợp question + answer)
- Xác validation columns và thống kê dataset

### embeddings.py
- Load SentenceTransformer model (all-MiniLM-L6-v2, ~80 MB)
- Tạo embeddings mảng (384-dimensional vectors)
- Build FAISS index với IndexFlatL2
- Cache index trên disk → skip regeneration

### retriever.py
- Lấy top-10 documents từ FAISS (semantic search)
- Load CrossEncoder model để rerank
- Predict relevance scores và lấy top-3
- Format output context cho LLM

### llm.py
- HTTP client cho Ollama API
- Check Ollama connection và model availability
- Generate responses từ gemma:2b
- Hỗ trợ streaming và non-streaming modes

### prompt_builder.py
- Xây dựng system prompt cho medical assistant
- Format context với source citations
- Xử lý context truncation (prevent token overflow)

### main.py
- RAGHealthcareAssistant class: pipeline chính
- Interactive CLI loop
- Setup flow: data → embeddings → index → retriever → LLM

## Performance Optimization

1. **FAISS Index Caching**: 
   - Tạo 1 lần (5-10 phút), reuse trong các lần sau
   - Được lưu tại `data/faiss_index.bin`

2. **Embedding Model**:
   - all-MiniLM-L6-v2: nhẹ (80 MB) nhưng hiệu quả
   - ~100ms/query (nhanh trên CPU)

3. **Retrieval + Reranking**:
   - Retrieve: 1-2ms (FAISS)
   - Rerank: 100-200ms (CrossEncoder)
   - Tổng: ~200-300ms

4. **LLM Generation**:
   - gemma:2b: khá nhanh (~1-2 tokens/sec trên CPU)
   - Response time: 5-30 giây (tùy độ dài câu trả lời)

**End-to-end latency**: ~10-30 giây/query

## Troubleshooting

### Lỗi: "Failed to connect to Ollama"
```
Error: Connection error: Ollama service not running at http://localhost:11434
```
**Giải pháp**:
```bash
# Terminal mới
ollama serve

# Hoặc trên Windows, khởi động Ollama Desktop
```

### Lỗi: "Model gemma:2b not found in Ollama"
```bash
# Verify model
ollama list

# Download nếu chưa có
ollama pull gemma:2b
```

### Lỗi: "CSV file not found"
<Ensure medquad.csv ở thư mục gốc>
```bash
ls medquad.csv
```

### Lỗi: Import Error
```bash
# Chắc chắn venv đã activate
source venv/bin/activate  # macOS/Linux
# hoặc
venv\Scripts\activate    # Windows

# Reinstall packages
pip install -r requirements.txt
```

### Lỗi: Out of Memory
- Giảm `RETRIEVAL_TOP_K` từ 10 → 5
- Giảm `RERANKING_TOP_K` từ 3 → 2
- Dùng `faiss-gpu` nếu có NVIDIA GPU

### Setup chậm (Downloading models)
- First run download embedding models (~500 MB)
- Kiểm tra internet connection
- Có thể skip log bằng cách set `LOG_LEVEL=WARNING` trong .env

## Advanced Configuration

### Sử dụng GPU (NVIDIA)

```bash
# Uninstall CPU version
pip uninstall faiss-cpu -y

# Install GPU version
pip install faiss-gpu

# Cài CUDA toolkit (bạn cần NVIDIA GPU)
# Làm theo: https://developer.nvidia.com/cuda-toolkit
```

### Thay đổi embedding model

Trong `.env`:
```
EMBEDDING_MODEL_NAME=sentence-transformers/all-mpnet-base-v2
```

Các lựa chọn phổ biến:
- `all-MiniLM-L6-v2` (384-dim, 80 MB) - mặc định, balance tốt
- `all-mpnet-base-v2` (768-dim, 430 MB) - chính xác hơn, chậm hơn
- `distiluse-base-multilingual-cased-v1` (512-dim) - hỗ trợ đa ngôn ngữ

### Tuning Ollama Response

Trong `src/llm.py`, phương thức `generate()`:
```python
payload = {
    "model": self.model_name,
    "prompt": prompt,
    "temperature": 0.7,        # Thấp = determinictic, Cao = creative
    "num_predict": 500,        # Max tokens
    "top_k": 40,              # Top-k sampling
    "top_p": 0.9,             # Nucleus sampling
}
```

## Kiểm tra (Testing)

Chạy một câu hỏi đơn giản sau setup:

```python
from src.main import RAGHealthcareAssistant

assistant = RAGHealthcareAssistant()
assistant.setup()

result = assistant.answer_question("What is diabetes?")
print(result["answer"])
```

Nên thấy câu trả lời về diabetes áp dụng từ medical knowledge base trong vòng 10-30 giây.

## API Reference

### RAGHealthcareAssistant

```python
# Initialize
assistant = RAGHealthcareAssistant(
    csv_path="medquad.csv",
    index_path="data/faiss_index.bin"
)

# Setup (load data, embeddings, models)
assistant.setup()

# Answer question
result = assistant.answer_question(
    query="Question here",
    retrieval_k=10,      # Documents to retrieve
    reranking_k=3,       # Final documents
    verbose=True         # Print steps
)

# Result structure:
{
    "query": "...",
    "answer": "...",
    "sources": [
        {
            "question": "...",
            "source": "...",
            "focus_area": "...",
            "score": 0.95
        }
    ],
    "sources_text": "...",
    "retrieved_count": 3,
    "status": "success"
}
```

## Limitations & Future Work

### Hiện tại:
- Chỉ hỗ trợ tiếng Anh
- Limit context đến ~3000 characters
- Chậm trên CPU (ideal: GPU)

### Cải tiến tiếp:
- Multilingual support (embedding models khác)
- Caching embeddings để tái sử dụng
- Fine-tune reranking model trên medical data
- Web UI (FastAPI + React)
- Document metadata filtering (by source, focus area)

## References

- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [Sentence-Transformers](https://www.sbert.net/)
- [Cross-Encoders](https://www.sbert.net/docs/cross-encoders/pretrained-models.html)
- [Ollama](https://ollama.ai/)
- [MedQuAD Dataset](https://github.com/abachaa/MedQuAD)

## License & Attribution

- MedQuAD dataset: Các Q&A từ NIH, Mayo Clinic, WebMD v.v.
- Models: HuggingFace community transformers
- FAISS: Facebook AI

## Support

Có vấn đề? Check:
1. Ollama service running: `ollama serve`
2. gemma:2b available: `ollama list`
3. medquad.csv exists
4. Dependencies installed: `pip list`
5. Python 3.10+: `python --version`

---

**Version**: 1.0.0  
**Last Updated**: April 2026
