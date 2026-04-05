# Hướng dẫn Cài đặt RAG Healthcare Assistant (Tiếng Việt)

## Yêu cầu trước khi cài đặt

- **Python**: 3.10.11 hoặc cao hơn
- **Ollama**: Đã cài đặt tại [https://ollama.ai](https://ollama.ai)
- **RAM**: Tối thiểu 8 GB (khuyến nghị 16 GB)
- **File CSV**: `medquad.csv` (bạn đã có)

---

## Bước 1: Chuẩn bị Ollama

### Tải và cài đặt Ollama

**Windows/macOS:**
1. Truy cập [https://ollama.ai](https://ollama.ai)
2. Tải phiên bản phù hợp với hệ điều hành
3. Cài đặt như ứng dụng bình thường

**Linux:**
```bash
curl https://ollama.ai/install.sh | sh
```

### Tải model gemma:2b

Sau khi Ollama được cài, mở Terminal (Powershell trên Windows) và chạy:

```bash
ollama pull gemma:2b
```

Quá trình tải khoảng 5-10 phút (kích thước ~1.6 GB), tùy tốc độ internet.

### Xác minh cài đặt

```bash
ollama list
```

Bạn sẽ thấy kết quả tương tự:
```
NAME            ID              SIZE      MODIFIED
gemma:2b        1234567890ab    1.6 GB    2 hours ago
```

---

## Bước 2: Chuẩn bị Python Environment

### 2.1 Kiểm tra phiên bản Python

```bash
python --version
# Kết quả: Python 3.10.11 hoặc cao hơn
```

Nếu chưa cài Python 3.10+, tải từ [python.org](https://www.python.org/downloads/)

### 2.2 Tạo Virtual Environment (khuyến cáo)

Virtual environment giúp cách ly các dependency của dự án.

```bash
# Di chuyển đến thư mục dự án
cd "d:\CÁC NỀN TẢNG DỮ LIỆU\GK"

# Tạo virtual environment
python -m venv venv
```

### 2.3 Kích hoạt Virtual Environment

**Windows (Powershell):**
```powershell
venv\Scripts\Activate.ps1
```

Nếu gặp lỗi về `execution policy`, chạy:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Sau đó chạy lại lệnh Activate.ps1.

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

Sau khi kích hoạt, dòng lệnh sẽ có `(venv)` ở đầu:
```
(venv) C:\...>
```

---

## Bước 3: Cài đặt Dependencies

### 3.1 Cập nhật pip

```bash
python -m pip install --upgrade pip
```

### 3.2 Cài đặt thư viện từ requirements.txt

```bash
pip install -r requirements.txt
```

**Lưu ý**: Lần đầu cài sẽ tải khoảng 500 MB model embeddings, mất 5-10 phút.

### 3.3 Xác minh cài đặt

Sau khi hoàn tất, chạy lệnh kiểm tra:

```bash
python -c "import pandas; import torch; import faiss; print('✓ All packages installed correctly')"
```

Nếu không có lỗi, cài đặt thành công.

---

## Bước 4: Chuẩn bị Dữ liệu

### 4.1 Xác minh file CSV

Đảm bảo `medquad.csv` ở thư mục gốc dự án:

```
rag-healthcare-assistant/
└── medquad.csv  ← File phải ở đây
```

Kiểm tra bằng lệnh:

**Windows:**
```powershell
Test-Path medquad.csv
# Kết quả: True (hay dir medquad.csv)
```

**Linux/macOS:**
```bash
ls -lh medquad.csv
```

### 4.2 Xác minh cấu trúc CSV

```bash
# Xem 2 dòng đầu của CSV
head -2 medquad.csv
```

Bạn sẽ thấy:
```
question,answer,source,focus_area
"What is Glaucoma?","Glaucoma is...",NIHSeniorHealth,Glaucoma
```

---

## Bước 5: Cấu hình Project

### 5.1 Tạo file .env

```bash
# Copy từ template
copy .env.example .env  # Windows
# hoặc
cp .env.example .env    # Linux/macOS
```

### 5.2 Chỉnh sửa .env (tuỳ chọn)

Mở file `.env` bằng text editor (VS Code, Notepad++, etc):

```env
# Thường không cần sửa, nhưng có thể tuỳ chỉnh:

# LLM lokale
OLLAMA_MODEL=gemma:2b
OLLAMA_BASE_URL=http://localhost:11434

# Số tài liệu truy xuất (tăng = chính xác hơn nhưng chậm hơn)
RETRIEVAL_TOP_K=10       # Thường xuyên: 8-15
RERANKING_TOP_K=3        # Thường xuyên: 2-5

# Đường dẫn file
CSV_FILE_PATH=medquad.csv
FAISS_INDEX_PATH=data/faiss_index.bin

# Model embeddings (không nên thay đổi)
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
RERANKER_MODEL_NAME=cross-encoder/ms-marco-MiniLM-L-6-v2

# Log level (DEBUG/INFO/WARNING/ERROR)
LOG_LEVEL=INFO
```

Lưu lại sau khi chỉnh sửa (Ctrl+S).

---

## Bước 6: Chạy lần đầu tiên

### 6.1 Khởi chạy Ollama

Mở **Terminal/Powershell mới** (với virtual environment):

```bash
# Chắc chắn venv đang activate
# (venv) phải hiển thị ở đầu dòng lệnh

ollama serve
```

Terminal sẽ hiển thị:
```
Loading model...
7b model loaded 1.234GB
listening on...
```

**Giữ terminal này mở**, nó chính là Ollama service.

### 6.2 Chạy chương trình (Terminal mới)

Mở **Terminal/Powershell khác** và chạy:

```bash
# Chắc chắn nằm trong thư mục dự án
cd "d:\CÁC NỀN TẢNG DỮ LIỆU\GK"

# Kích hoạt virtual environment (nếu chưa)
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Chạy chương trình
python src/main.py
```

### 6.3 Quá trình Setup (lần đầu)

Lần đầu chạy sẽ mất 10-15 phút để:
1. Tải model embeddings (80 MB)
2. Tải model reranker (80 MB)
3. Đọc CSV
4. Tạo embeddings cho 47k câu hỏi
5. Xây dựng FAISS index

**Không đóng terminal, chờ đến khi thấy:**
```
==================================================
RAG Healthcare Assistant setup completed successfully!
==================================================

Your question:
```

### 6.4 Thử câu hỏi đầu tiên

Khi thấy prompt `Your question:`, nhập câu hỏi:

```
Your question: What is high blood pressure?

[Waiting 10-30 seconds...]

======================================================================
ANSWER:
----------------------------------------------------------------------
High blood pressure (hypertension) is a condition where blood pressure
in the arteries is consistently too high...
----------------------------------------------------------------------

Sources:
- Mayo Clinic (Hypertension)

Documents used: 3
======================================================================

Your question:
```

Thành công! Nhập `quit` để thoát.

---

## Bước 7: Kiểm tra Setup

Sau khi cài đặt, chạy script kiểm tra:

```bash
# (Virtual environment phải activate)
python test_setup.py
```

Script sẽ kiểm tra:
- ✓ Imports của các module
- ✓ Đọc CSV
- ✓ Kết nối Ollama
- ✓ Load embedding model

Tất cả màu xanh → Setup hoàn hảo!

---

## Cấu trúc Thư mục Sau Cài đặt

Sau lần chạy đầu tiên, thư mục sẽ có:

```
rag-healthcare-assistant/
├── src/                          # Code chính
├── data/
│   ├── medquad.csv              # Input (bạn cung cấp)
│   └── faiss_index.bin          # Output (tạo tự động, 100 MB)
├── models/                       # Cache models (tự động)
│   ├── sentence-transformers/
│   └── cross-encoder/
├── venv/                         # Virtual environment
├── .env                          # Configuration
├── requirements.txt              # Dependencies
├── README.md                     # Tài liệu
├── QUICKSTART.md                # Quick start
└── ...
```

---

## Chạy Lần Tiếp Theo

Lần tiếp theo chỉ mất <1 phút:

```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: RAG Assistant
cd "d:\CÁC NỀN TẢNG DỮ LIỆU\GK"
source venv/bin/activate        # Activate venv
python src/main.py              # Chạy
```

---

## Khắc Phục Sự Cố

### Lỗi: "Failed to connect to Ollama"

**Nguyên nhân**: Ollama service không chạy

**Cách sửa**:
```bash
# Terminal mới
ollama serve
```

Đảm bảo Ollama chạy ở terminal 1, RAG ở terminal 2.

### Lỗi: "Model gemma:2b not found"

**Nguyên nhân**: Model chưa được tải

**Cách sửa**:
```bash
ollama pull gemma:2b
ollama list  # Xác minh
```

### Lỗi: "CSV file not found"

**Nguyên nhân**: File medquad.csv không ở vị trí đúng

**Cách sửa**:
- Kiểm tra file nằm ở thư mục gốc dự án
- Windows: `dir medquad.csv`
- Linux: `ls medquad.csv`

### Lỗi: "ModuleNotFoundError"

**Nguyên nhân**: Virtual environment chưa activate hoặc packages chưa cài

**Cách sửa**:
```bash
# Activate venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Cài lại
pip install -r requirements.txt
```

### Lỗi: Quá chậm (>1 phút per query)

**Nguyên nhân**: Chạy LLM trên CPU

**Giải pháp**:
- Điều này bình thường! gemma:2b yêu cầu ~1-30 giây per câu trả lời
- Nếu muốn nhanh hơn: sử dụng GPU hoặc model nhỏ hơn

### Terminal yêu cầu mật khẩu ExecutionPolicy (Windows)

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Sử dụng Trong Code

Ngoài CLI interactve, bạn có thể dùng trong code Python:

```python
from src.main import RAGHealthcareAssistant

# Khởi tạo
assistant = RAGHealthcareAssistant()
assistant.setup()  # Lần đầu mất 10-15 phút

# Hỏi câu
result = assistant.answer_question("What is diabetes?")

print(result['answer'])
print(result['sources_text'])
```

Xem thêm tại `examples.py`

---

## Tiếp Theo

1. ✅ Cài đặt hoàn tất
2. ✓ Chạy `python src/main.py` để thử
3. 📖 Đọc [README.md](README.md) để hiểu sâu hơn
4. 🔧 Tùy chỉnh trong `src/config.py` nếu cần

---

## FAQ

**Q: Cần internet để chạy?**  
A: Không! Tất cả chạy locally. Chỉ cần internet lúc tải model lần đầu.

**Q: Làm sao để sử dụng model khác?**  
A: Sửa `OLLAMA_MODEL` trong `.env`, ví dụ `llama2`, `mistral`, rồi `ollama pull <model>`

**Q: Tại sao chậm?**  
A: LLM chạy trên CPU bình thường chậm. Điều này bình thường. Muốn nhanh: dùng GPU hoặc model nhỏ hơn.

**Q: Dữ liệu của tôi an toàn?**  
A: Có! Dữ liệu không gửi đâu, chỉ xử lý locally.

**Q: Có thể thêm dữ liệu khác?**  
A: Có! Thêm dữ liệu vào CSV với cùng format, xóa `data/faiss_index.bin`, chạy lại.

---

## Tài liệu Thêm

- [QUICKSTART.md](QUICKSTART.md) - Hướng dẫn nhanh
- [README.md](README.md) - Tài liệu đầy đủ
- [STRUCTURE.md](STRUCTURE.md) - Chi tiết kiến trúc
- [examples.py](examples.py) - Ví dụ code

---

**Bạn đã sẵn sàng! Chạy: `python src/main.py`**

---

Cập nhật: Tháng 4 năm 2026  
Phiên bản: 1.0.0
