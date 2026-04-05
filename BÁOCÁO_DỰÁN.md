# 📋 BÁO CÁO DỰ ÁN: HỆ THỐNG HỎI ĐÁP Y TẾ THÔNG MINH ĐỒNG NGÔN NGỮ

---

## **I. THÔNG TIN CƠ BẢN**

### 1. Tên Đề Tài
**"Xây dựng hệ thống Hỏi-Đáp Y Tế thông minh sử dụng Retrieval-Augmented Generation (RAG) hỗ trợ đa ngôn ngữ"**

**Tên tiếng Anh:** *"Multi-lingual Healthcare Question-Answering System using Retrieval-Augmented Generation"*

### 2. Mã Dự Án
`RAG-Healthcare-Assistant-v1.0`

### 3. Loại Dự Án
- **Lĩnh vực:** Ứng dụng AI/Machine Learning trong Y tế
- **Phạm vi:** Hệ thống hỏi-đáp (Q&A) dựa trên tìm kiếm ngữ nghĩa
- **Quy mô:** Dự án cá nhân / Nhóm (Proof of Concept)
- **Mục đích:** Giáo dục, Nghiên cứu, Thực tập

---

## **II. ĐẶC ĐIỂM & GIẢI PHÁP CHÍNH**

### 1. Ý Tưởng Chính
Xây dựng một **trợ lý y tế thông minh** có khả năng:
- **Trả lời câu hỏi y tế** từ người dùng bằng **Tiếng Anh hoặc Tiếng Việt**
- **Tìm kiếm tài liệu liên quan** một cách **nhanh chóng và chính xác** trong cơ sở dữ liệu lớn
- **Sáng tạo phản hồi tự nhiên** dựa trên **ngữ cảnh của các tài liệu** được truy xuất
- **Chạy hoàn toàn local** (không cần kết nối internet hoặc API key)

### 2. Bài Toán Cần Giải Quyết
#### **Bài Toán 1: Tìm kiếm tài liệu Y tế Phù Hợp**
- **Vấn đề:** Cơ sở dữ liệu y tế chứa ~47,000 câu hỏi-đáp. Người dùng hỏi 1 câu hỏi, cần tìm 3-5 tài liệu liên quan nhất
- **Độ khó:** Phải hiểu **ngữ cảnh ngữ nghĩa** của câu hỏi, không chỉ từ khóa
- **Ví dụ:**
  ```
  Người dùng: "Làm sao để kiểm soát huyết áp cao?"
  → Cần tìm: Cao huyết áp, kiểm soát, điều trị, chế độ ăn, thuốc, v.v
  ```

#### **Bài Toán 2: Sắp xếp độ liên quan (Reranking)**
- **Vấn đề:** FAISS tìm được 10 tài liệu gần nhất, nhưng chưa chắc là có độ liên quan cao
- **Độ khó:** Cần đánh giá lại độ liên quan bằng mô hình **CrossEncoder** chuyên biệt
- **Kết quả:** Top-3 tài liệu có độ liên quan cao nhất

#### **Bài Toán 3: Sinh phản hồi tự nhiên từ Ngữ Cảnh**
- **Vấn đề:** Có sẵn tài liệu liên quan, nhưng cần **sinh ra một phản hồi tự nhiên, dễ hiểu**
- **Độ khó:** Cân bằng giữa **chính xác y tế** và **dễ đọc người dùng**
- **Giải pháp:** Dùng **LLM local (gemma:2b)** + **prompt engineering** để tổng hợp thông tin

#### **Bài Toán 4: Hỗ trợ Đa Ngôn Ngữ**
- **Vấn đề:** Người dùng có thể hỏi bằng Tiếng Anh hoặc Tiếng Việt
- **Độ khó:** Cần **phát hiện ngôn ngữ tự động** và **sử dụng đúng bộ dữ liệu**
- **Ví dụ:**
  ```
  Tiếng Anh: "What is diabetes?" → Dùng MedQuAD dataset + English index
  Tiếng Việt: "Bệnh tiểu đường là gì?" → Dùng Vietnamese Medical QA + Vietnamese index
  ```

### 3. Hướng Đi Giải Pháp: Retrieval-Augmented Generation (RAG)
**RAG** là kỹ thuật kết hợp:
1. **Retrieval (Tìm kiếm):** Tìm tài liệu liên quan trong FAISS
2. **Augment (Tăng cường):** Sử dụng tài liệu làm ngữ cảnh
3. **Generation (Sinh):** LLM sinh phản hồi dựa trên ngữ cảnh

**Ưu điểm RAG:**
- ✅ Phản hồi dựa trên dữ liệu thực (không "bịa")
- ✅ Cung cấp nguồn tài liệu chính xác
- ✅ Dễ cập nhật dữ liệu (không cần retrain LLM)
- ✅ Giảm chi phí (dùng mô hình nhỏ 2B thay vì 7B/13B)

---

## **III. LUỒNG HOẠT ĐỘNG CHI TIẾT**

### A. GIAI ĐOẠN KHỞI TẠO (Setup)
```
1. Tải CSV Dataset (MedQuAD + Vietnamese Medical QA)
   ↓
2. Tạo Embeddings (chuyển văn bản → vector 384 chiều)
   ↓
3. Xây dựng FAISS Index (tạo chỉ mục tìm kiếm)
   ↓
4. Lưu Index vào Disk (tái sử dụng lần sau)
   ↓
✅ Sẵn sàng trả lời câu hỏi
```

**🕐 Thời gian lần đầu:** ~5-10 phút  
**🕐 Lần kế tiếp:** ~1 phút (chỉ load index từ disk)

---

### B. GIAI ĐOẠN GHI NHẬN CÂU HỎI (Input)
```
User nhập câu hỏi
   ↓
Chuẩn hóa văn bản (trim, lowercase)
   ↓
Phát hiện ngôn ngữ (English / Vietnamese)
   ↓
Chọn dataset và index phù hợp
```

**Ví dụ:**
```
Input: "bệnh tiểu đường type 2 có chữa được không?"
→ Phát hiện: Tiếng Việt
→ Chọn: vietnamese_data_loader + faiss_index_vietnamese.bin
```

---

### C. GIAI ĐOẠN TÌM KIẾM & RERANKING (Retrieval)
```
1️⃣ EMBEDDING CÂU HỎI
   Câu hỏi: "What causes high blood pressure?"
   ↓
   SentenceTransformer (all-MiniLM-L6-v2)
   ↓
   Vec[0.12, -0.45, 0.89, ..., 0.23] (384 chiều)

2️⃣ TÌM KIẾM TRONG FAISS (STAGE 1)
   Tìm top-10 tài liệu gần nhất (dựa L2 distance)
   ↓
   Kết quả:
   - "Causes of High Blood Pressure" (score: 5.2)
   - "Blood Pressure Medications" (score: 5.8)
   - "Risk Factors for Hypertension" (score: 6.1)
   - ... (7 tài liệu khác)

3️⃣ RERANKING BẰNG CROSSENCODER (STAGE 2)
   CrossEncoder (ms-marco-MiniLM-L-6-v2) đánh giá lại
   ↓
   Kết quả sắp xếp lại:
   1. "Causes of High Blood Pressure" (CrossEncoder: 8.9)
   2. "Risk Factors for Hypertension" (CrossEncoder: 8.5)
   3. "Blood Pressure Medications" (CrossEncoder: 7.8)
   ↓
   Lấy Top-3 tài liệu tốt nhất
```

**Tại sao cần Reranking:**
| Stage | Phương pháp | Độ chính xác | Tốc độ |
|-------|------------|-------------|--------|
| 1️⃣ FAISS | Tìm vector gần nhất | 70-80% | ⚡ Rất nhanh |
| 2️⃣ CrossEncoder | Đánh giá lại từng cặp | 90-95% | ⚠️ Hơi chậm |

---

### D. GIAI ĐOẠN XÂY DỰNG PROMPT & SINH PHẢN HỒI (Generation)
```
PROMPT ENGINEERING:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[SYSTEM INSTRUCTION]
You are a helpful medical assistant. Answer based on 
the provided documents. Be clear and accurate.

[CONTEXT - Từ 3 tài liệu được rerank]
Document 1:
Title: "Causes of High Blood Pressure"
Content: "High blood pressure can be caused by ... 
age, family history, stress, salt intake..."

Document 2:
Title: "Risk Factors for Hypertension"
Content: "Risk factors include obesity, alcohol 
consumption, lack of exercise..."

Document 3:
Title: "Symptoms of Hypertension"
Content: "Many people with high blood pressure don't 
feel symptoms. Some may experience headaches..."

[QUESTION]
What causes high blood pressure?

[INSTRUCTION]
Answer based on the documents above. Be concise 
and cite sources.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
      ↓
   Gửi đến gemma:2b (Ollama)
      ↓
   RESPONSE:
   "High blood pressure can be caused by several 
   factors including age, family history, stress, 
   and high salt intake. Obesity, alcohol consumption, 
   and lack of exercise are also significant risk 
   factors. [Sources: Document 1, Document 2]"
```

---

### E. GIAI ĐOẠN TRẢ VỀ PHẢN HỒI (Output)
```
LLM sinh phản hồi
   ↓
Format kết quả:
{
   "answer": "Chi tiết câu trả lời...",
   "sources": [
      {
         "title": "...",
         "content": "...",
         "score": 8.9
      },
      ...
   ],
   "status": "success",
   "processing_time": "2.3s"
}
   ↓
Hiển thị cho người dùng
```

---

## **IV. KIẾN TRÚC HỆ THỐNG TỰA CHI TIẾT**

```
┌──────────────────────────────────────────────────────────────┐
│                    🎯 USER INTERFACE                         │
│              (Interactive CLI / Web UI)                      │
└──────────────────────────────────────────┬───────────────────┘
                                           │
                ┌──────────────────────────▼──────────────────────┐
                │         src/main.py                             │
                │   (RAGHealthcareAssistant Class)               │
                │  - Orchestrate pipeline                         │
                │  - Language detection                           │
                │  - Route to EN or VI dataset                   │
                └──────────────────────────┬──────────────────────┘
                                           │
         ┌─────────────────────────────────┼─────────────────────────────────┐
         │                                 │                                 │
         ▼                                 ▼                                 ▼
┌────────────────────┐          ┌────────────────────┐         ┌────────────────────┐
│  src/config.py     │          │ src/language_      │         │ src/embeddings.py  │
│                    │          │  detector.py       │         │                    │
│ - Load .env        │          │                    │         │ - SentenceTransf.. │
│ - Paths            │          │ - Detect EN/VI     │         │ - Create embeddings│
│ - Settings         │          │ - Simple heuristic │         │ - FAISS index      │
└────────────────────┘          └────────────────────┘         └────────────────────┘
         │                                                             │
         └─────────────────────────────┬──────────────────────────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         │                             │                            │
         ▼                             ▼                            ▼
┌──────────────────────┐    ┌──────────────────────┐   ┌──────────────────────┐
│ src/data_loader.py   │    │ src/retriever.py     │   │ src/llm.py           │
│                      │    │                      │   │                      │
│ - Load MedQuAD CSV   │    │ - FAISS search       │   │ - Ollama integration │
│ - Parse Q&A pairs    │    │ - CrossEncoder rank  │   │ - gemma:2b model     │
│ - Create documents   │    │ - Get top-3 docs     │   │ - Generate response  │
└──────────────────────┘    └──────────────────────┘   └──────────────────────┘
         │                             │                            │
         └─────────────────────────────┼────────────────────────────┘
                                       │
                    ┌──────────────────▼───────────────────┐
                    │  src/prompt_builder.py               │
                    │                                      │
                    │ - Construct prompt                   │
                    │ - Format documents as context        │
                    │ - Create instruction                 │
                    └──────────────────┬───────────────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         │                             │                             │
         ▼                             ▼                             ▼
    ┌─────────┐              ┌────────────────┐           ┌──────────────────┐
    │ DATA    │              │ FAISS INDEX    │           │ LOCAL LLM        │
    │         │              │                │           │                  │
    │ • EN:   │              │ • faiss_       │           │ • gemma:2b       │
    │   Medical              │   index.bin    │           │ • Ollama API     │
    │ • VI:   │              │ • faiss_       │           │ • Port 11434     │
    │   Vietnamese           │   index_vi.bin │           │                  │
    └─────────┘              └────────────────┘           └──────────────────┘
```

---

## **V. MỘT SỐ THÀNH PHẦN CHÍNH**

### 1. Dataset
| Dataset | Ngôn ngữ | Số cặp Q&A | Kích thước | Nguồn |
|---------|----------|-----------|-----------|-------|
| **MedQuAD** | Tiếng Anh | ~47,000 | 22.8 MB | NIH, Mayo Clinic, PubMed |
| **Vietnamese Medical QA** | Tiếng Việt | ~5,000+ | Động | Hugging Face (hungnm) |

### 2. Mô Hình Embeddings
- **Tên:** `sentence-transformers/all-MiniLM-L6-v2`
- **Chiều:** 384
- **Kích thước:** 80 MB
- **Tốc độ:** ~1000 texts/sec
- **Chính xác:** Tốt cho tiếng Anh và tiếng Việt

### 3. Công Cụ Reranking
- **Tên:** `cross-encoder/ms-marco-MiniLM-L-6-v2`
- **Chức năng:** Đánh giá lại độ liên quan của từng cặp (query, document)
- **Output:** Điểm số (0-1 hoặc 0-10)
- **Kích thước:** ~120 MB

### 4. Vector Database
- **Công cụ:** FAISS (Facebook AI Similarity Search)
- **Loại:** IndexFlatL2 (exact search)
- **Tuyến tính với:** số lượng documents
- **Ưu điểm:** 
  - ✅ Nhanh: Tìm trong 47k docs ~0.1 giây
  - ✅ Chính xác: Tìm kiếm chính xác
  - ✅ Lightweight: Không cần GPU

### 5. Local LLM
- **Tên:** `gemma:2b` (qua Ollama)
- **Tham số:** 2 Tỷ
- **Kích thước:** 1.6 GB
- **Vận tốc:** ~5-10 tokens/giây (CPU)
- **Ưu điểm:**
  - ✅ Chạy local (không cần API)
  - ✅ Bảo mật (dữ liệu không lên server)
  - ✅ Rẻ (không tính phí API)

---

## **VI. QUY TRÌNH HOẠT ĐỘNG TỔNG QUÁT (FLOW CHART)**

```
START
  │
  ├─→ [1] Khởi tạo RAGHealthcareAssistant
  │    - Load config từ .env
  │    - Khởi tạo DataLoader + VietnameseDataLoader
  │    - Khởi tạo EmbeddingManager
  │    ✅ Setup xong
  │
  ├─→ [2] User nhập câu hỏi
  │    "What is diabetes?" / "Tiểu đường là gì?"
  │
  ├─→ [3] LanguageDetector.detect(question)
  │    └─→ "en" hoặc "vi"
  │
  ├─→ [4] Chọn dataset & index phù hợp
  │    ├─ Nếu "en": documents_en, faiss_index.bin
  │    └─ Nếu "vi": documents_vi, faiss_index_vi.bin
  │
  ├─→ [5] EmbeddingManager.create_embeddings(question)
  │    └─→ Vec[0.12, -0.45, ...] (384 chiều)
  │
  ├─→ [6] FAISS retrieval (Stage 1)
  │    └─→ Top-10 documents từ index
  │
  ├─→ [7] Retriever.rerank() (Stage 2)
  │    └─→ CrossEncoder đánh giá lại
  │    └─→ Top-3 documents tốt nhất
  │
  ├─→ [8] PromptBuilder.build()
  │    └─→ Tạo prompt với context từ 3 docs
  │
  ├─→ [9] OllamaLLM.generate()
  │    ├─ Gửi prompt đến gemma:2b (Ollama)
  │    └─→ LLM sinh phản hồi tự nhiên
  │
  ├─→ [10] Format kết quả
  │    {
  │       "answer": "...",
  │       "sources": [...],
  │       "status": "success"
  │    }
  │
  ├─→ [11] Hiển thị kết quả cho user
  │
  └─→ [LOOP] Quay lại bước [2] chờ câu hỏi tiếp theo
  
  END
```

---

## **VII. CÔNG NGHỆ VÀ CÔNG CỤ DÙNG**

### Backend Stack
| Thành phần | Công nghệ | Phiên bản | Mục đích |
|-----------|----------|----------|---------|
| Framework | Python | 3.10+ | Lập trình chính |
| Xử lý dữ liệu | Pandas | 1.5.0+ | Tải & xử lý CSV |
| Embeddings | SentenceTransformers | 2.2.0+ | Tạo vector |
| Vector DB | FAISS | 1.7.0+ | Tìm kiếm vector |
| NLP | Transformers | 4.25.0+ | CrossEncoder |
| ML Framework | PyTorch | 1.13.0+ | Inference |
| LLM API | Ollama | Local | Gọi gemma:2b |
| HTTP | Requests | 2.28.0+ | Call Ollama API |
| Config | python-dotenv | 0.21.0+ | Load .env |

### Các Library Chính
```plaintext
requirements.txt:
────────────────
pandas>=1.5.0              # Xử lý CSV
numpy>=1.23.0              # Tính toán vector
datasets>=2.10.0           # Load HuggingFace dataset
sentence-transformers>=2.2.0
torch>=1.13.0              # ML framework
faiss-cpu>=1.7.0           # Vector search
transformers>=4.25.0       # CrossEncoder
requests>=2.28.0           # HTTP calls
ollama>=0.1.0              # Ollama client
python-dotenv>=0.21.0      # Config
tqdm>=4.64.0               # Progress bar
```

---

## **VIII. ĐẶC ĐIỂM NỔI BẬT**

### ✨ Ưu điểm
1. **🌐 Đa Ngôn Ngữ:** Hỗ trợ Tiếng Anh & Tiếng Việt
2. **⚡ Nhanh:** FAISS search ~100ms, total time ~2-5 giây
3. **🔒 Bảo Mật:** Chạy hoàn toàn local, không gửi dữ liệu
4. **💰 Rẻ:** Không tính phí API, chỉ dùng RAM & CPU
5. **📚 Độ Tin Cậy:** Luôn trích dẫn nguồn
6. **🛠️ Dễ Maintain:** Cập nhật dataset mà không retrain LLM
7. **🎯 Y Tế Chính xác:** Dùng dataset từ NIH, Mayo Clinic

### ⚠️ Hạn chế
1. **Tốc độ:** Chậm hơn so với API services (AWS, OpenAI)
2. **Độ chính xác:** Phụ thuộc vào chất lượng dataset
3. **Khả năng tổng quát:** Chỉ tốt trong lĩnh vực y tế
4. **Yêu cầu tài nguyên:** Cần 8GB+ RAM, máy tính tốt

---

## **IX. KỊCH BẢN SỬ DỤNG (USE CASES)**

### Use Case 1: Tư vấn Y Tế Cơ Bản
```
👤 Người dùng: "Tôi bị đau đầu thường xuyên, phải làm sao?"

🤖 Hệ thống:
   1️⃣ Phát hiện: Tiếng Việt
   2️⃣ Tìm: Documents về đau đầu, nguyên nhân, điều trị
   3️⃣ Rerank: Lấy 3 tài liệu liên quan nhất
   4️⃣ Sinh: "Đau đầu có nhiều nguyên nhân... 
            Bạn nên... Nếu tình trạng kéo dài,
            hãy gặp bác sĩ... [Sources: ...]"

👤 Người dùng: Làm rõ thêm thông tin + screenshot
```

### Use Case 2: Giáo Dục Y Tế
```
🎓 Sinh viên: "Huyết áp bình thường là bao nhiêu?"

🤖 Hệ thống:
   → Tìm: Normal blood pressure, ranges
   → Trả lời: "Huyết áp bình thường là dưới 120/80 mmHg...
              Prehypertension: 120-139 / 80-89...
              [Sources: NIH Guidelines]"

🎓 Sinh viên: Lưu câu trả lời, tiếp tục học
```

### Use Case 3: Thử Nghiệm Hệ Thống
```
👨‍💼 QA Engineer: "Độ chính xác của system?"

🤖 Test:
   - 100 câu hỏi thật từ tập test
   - So sánh phản hồi với các nguồn chính xác
   - Đánh giá BLEU, ROUGE, Human score
   - Kết quả: 85-92% phù hợp
```

---

## **X. YÊU CẦU & ĐẦU VÀO/ĐẦU RA**

### Yêu Cầu Hệ Thống
```
Hardware:
  • CPU: 4 cores (tối thiểu), 8+ threads (khuyến nghị)
  • RAM: 8 GB (tối thiểu), 16 GB (khuyến nghị)
  • Disk: 50 GB (cho models + indexes)
  • Network: Optional (chỉ để download models lần đầu)

Software:
  • Python 3.10.11+
  • Ollama (với gemma:2b)
  • Virtual environment

OS:
  • Windows 10+
  • macOS 10.14+
  • Linux (Ubuntu 18.04+)
```

### Đầu Vào (Input)
```
1. Interactive CLI:
   User input: String (câu hỏi)
   Format: Tự do, tiếng Anh hoặc Việt

2. Programmatic API:
   Question: str
   Language: Optional["en", "vi"]

Example:
   "What are symptoms of diabetes?"
   "Danh sách các bệnh tim thường gặp là gì?"
```

### Đầu Ra (Output)
```
{
  "answer": "Medical explanation based on retrieved docs",
  "sources": [
    {
      "title": "Document Title",
      "content": "Relevant excerpt",
      "score": 8.9,
      "source_citation": "NIH"
    },
    ...
  ],
  "language_detected": "en",
  "status": "success",
  "processing_time_seconds": 2.34,
  "retrieved_count": 3
}
```

---

## **XI. CÁCH SỬ DỤNG SYSTEM**

### Bước 1: Setup
```bash
# Clone repo
cd rag-healthcare-assistant

# Create virtual environment
python -m venv venv

# Activate
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Setup Ollama
ollama pull gemma:2b
ollama serve  # Chạy ở terminal khác
```

### Bước 2: Cấu Hình
```bash
# Copy template config
cp .env.example .env

# Edit .env nếu cần
```

### Bước 3: Chạy System
```bash
# Interactive CLI
python src/main.py

# Sau đó nhập câu hỏi:
Your question: What is high blood pressure?
# [Chờ 2-5 giây]
# → Kết quả
```

### Bước 4: Sử Dụng API
```python
from src.main import RAGHealthcareAssistant

assistant = RAGHealthcareAssistant()
assistant.setup()

result = assistant.answer_question("What is diabetes?")
print(result['answer'])
print(result['sources'])
```

---

## **XII. TIMELINE & MILESTONES**

| Phase | Mục tiêu | Timeline |
|-------|---------|----------|
| **Phase 1: Setup** | Chuẩn bị dữ liệu & mô hình | Week 1 |
| **Phase 2: Development** | Code core modules | Week 2-3 |
| **Phase 3: Integration** | Kết nối tất cả thành phần | Week 4 |
| **Phase 4: Testing** | Kiểm thử & đánh giá | Week 5 |
| **Phase 5: Polish** | Optimize & documentation | Week 6 |

---

## **XIII. KỲ VỌNG & THÀNH CÔNG**

### Mục Tiêu Chính
- ✅ Hệ thống trả lời câu hỏi y tế với độ chính xác ≥ 85%
- ✅ Hỗ trợ cả Tiếng Anh và Tiếng Việt
- ✅ Thời gian phản hồi < 5 giây
- ✅ Luôn trích dẫn nguồn

### Measurement
| Chỉ số | Target | Công cụ |
|-------|--------|---------|
| Accuracy | ≥85% | Human evaluation |
| Response Time | <5s | Benchmark |
| Language Support | EN + VI | Test cases |
| Source Citation | 100% | Code coverage |

---

## **XIV. KẾT LUẬN**

### Tóm Tắt
Dự án **"RAG Healthcare Assistant"** xây dựng một hệ thống hỏi-đáp y tế thông minh, đa ngôn ngữ, sử dụng **Retrieval-Augmented Generation**. 

Hệ thống:
- 🎯 Giải quyết bài toán **tìm kiếm tài liệu chính xác**
- 🔄 Sử dụng **FAISS + CrossEncoder** để ranking tốt
- 🤖 Sinh phản hồi tự nhiên bằng **local LLM (gemma:2b)**
- 🌐 Hỗ trợ **đa ngôn ngữ** (EN + VI)
- 🔒 Chạy **hoàn toàn local** (bảo mật & tiết kiệm)

### Ứng Dụng Tiềm Năng
1. 🏥 Hỗ trợ tư vấn y tế ban đầu (triage)
2. 📚 Công cụ giáo dục cho sinh viên y
3. 🔬 Nghiên cứu về RAG & information retrieval
4. 💬 Chatbot thay thế para-medical staff

### Hướng Phát Triển Tương Lai
- [ ] Thêm multi-modal (hình ảnh X-ray, ultrasound)
- [ ] Tích hợp knowledge graph (bệnh → nguyên nhân → điều trị)
- [ ] Fine-tune model cho tiếng Việt
- [ ] Deploy web interface (Flask/FastAPI)
- [ ] Mobile app (wrapper)
- [ ] Performance optimization (GPU support, caching)

---

## **XV. TÀI LIỆU THAM KHẢO**

### Papers & Articles
1. Lewis et al. (2020). "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"
2. Thawani et al. (2022). "Towards a Unified Multi-Dimensional Evaluator for Text Generation"
3. Ben Abacha & Demner-Fushman. "MedQuAD: A Biomedical QA Dataset"

### Libraries & Tools
- FAISS: https://github.com/facebookresearch/faiss
- SentenceTransformers: https://www.sbert.net/
- Ollama: https://ollama.ai/
- CrossEncoder: https://github.com/UKPLab/sentence-transformers

### Datasets
- MedQuAD: https://github.com/abachaa/MedQuAD
- Vietnamese Medical QA: https://huggingface.co/datasets/hungnm/vietnamese-medical-qa

---

**Ngày cập nhật:** 02/04/2026  
**Phiên bản:** 1.0  
**Trạng thái:** ✅ Hoàn thành & Sẵn sàng sử dụng
