# 📊 Data Warehouse - Hướng Dẫn Sử Dụng

## **Tổng Quan**

Data Warehouse được tích hợp vào RAG system để:
- 📈 **Phân tích** hệ thống (bệnh nào hot nhất, source nào tốt nhất)
- 📊 **Báo cáo** performance (thời gian phản ứng, độ hài lòng)
- 🎯 **Tối ưu** (cải thiện chất lượng dựa trên dữ liệu)
- 📱 **Business Intelligence** (insights cho quản lý)

---

## **Cấu Trúc Data Warehouse**

### **Schema (Star Schema)**

```
FACT TABLE:
  fact_healthcare_questions
  ├─ question_id
  ├─ question_text
  ├─ disease_id (FK)
  ├─ source_id (FK)
  ├─ language_id (FK)
  ├─ date_asked_id (FK)
  ├─ retrieval_score
  ├─ reranking_score
  ├─ user_satisfaction
  ├─ response_time_ms
  └─ ...

DIMENSION TABLES:
  ├─ dim_disease (disease_id, disease_name, category)
  ├─ dim_source (source_id, source_title, author)
  ├─ dim_language (language_id, language_code, language_name)
  └─ dim_date (date_id, date_value, month, year)
```

---

## **Cách Hoạt Động**

### **1. Tự động Logging (Khi chạy RAG)**

Mỗi khi user hỏi câu hỏi:
```
User asks → RAG pipeline → Generate answer → Log to warehouse
```

**File:** `src/data_warehouse.py` (class `DataWarehouseETL`)

**Dữ liệu được log:**
- Question text & ID
- Disease detected
- Source retrieved
- Language detected
- RAG metrics (embedding score, reranking score)
- LLM metrics (tokens, response time)
- Quality metrics (user satisfaction)

### **2. Phân Tích (Chạy script riêng)**

```bash
python analyze_warehouse.py
```

**File:** `src/warehouse_queries.py` (class `WarehouseAnalytics`)

**Các query:**
- Top diseases
- Top sources
- Language distribution
- Response time analysis
- Satisfaction distribution
- Helpfulness rate

---

## **Demo Sử Dụng**

### **A. Chạy RAG System (tự động log dữ liệu)**

```bash
# Terminal 1: Khởi động Ollama
ollama serve

# Terminal 2: Chạy RAG system
python src/main.py

# Hỏi câu hỏi
Your question: What is diabetes?
→ Hệ thống trả lời + log vào warehouse

Your question: Tiểu đường là gì?
→ Hệ thống trả lời + log vào warehouse

... (hỏi thêm nhiều câu)
```

### **B. Phân Tích Warehouse (sau khi đã log dữ liệu)**

```bash
python analyze_warehouse.py

# Output:
# ═══════════════════════════════════════════════════════════
# HEALTHCARE RAG SYSTEM - WAREHOUSE ANALYTICS REPORT
# ═══════════════════════════════════════════════════════════
#
# [SYSTEM PERFORMANCE]
#   • Total Questions Processed: 45
#   • Avg Response Time: 2345 ms
#   • Avg Retrieval Score: 8.3/10
#   • Avg Reranking Score: 8.8/10
#   • Avg User Satisfaction: 4.1/5
#
# [LANGUAGE DISTRIBUTION]
#   • English: 28 questions (62.2%)
#   • Vietnamese: 17 questions (37.8%)
#
# [TOP DISEASES]
#   • Diabetes: 12 questions (Score: 8.9, Satisfaction: 4.3/5)
#   • Hypertension: 8 questions (Score: 8.7, Satisfaction: 4.1/5)
#   ...
```

---

## **Các File Data Warehouse**

| File | Mục đích | Khóa |
|------|---------|------|
| `warehouse_models.py` | Schema definitions | `WarehouseSchema` |
| `data_warehouse.py` | ETL pipeline | `DataWarehouseETL` |
| `warehouse_queries.py` | OLAP queries | `WarehouseAnalytics` |
| `analyze_warehouse.py` | Utility script | Chạy trực tiếp |

---

## **Database Location**

```
data/healthcare_warehouse.db
└─ SQLite database (tự động tạo)
   └─ Tables:
      ├─ fact_healthcare_questions
      ├─ dim_disease
      ├─ dim_source
      ├─ dim_language
      └─ dim_date
```

---

## **Các Query Có Sẵn**

### **Performance Analysis**
```python
analytics.get_system_performance()
→ {'total_questions': 45, 'avg_response_time_ms': 2345, ...}
```

### **Dimension Analysis**
```python
analytics.get_top_diseases(limit=10)
→ [('Diabetes', 12, 8.9, 4.3), ...]

analytics.get_top_sources(limit=10)
→ [('NIH', 30, 8.8, 4.2), ...]
```

### **Language Analysis**
```python
analytics.get_language_distribution()
→ [('English', 28, 62.2), ('Vietnamese', 17, 37.8)]
```

### **Quality Metrics**
```python
analytics.get_satisfaction_distribution()
→ [(5, 15, 45.5), (4, 12, 36.4), ...]

analytics.get_helpfulness_rate()
→ {'helpful': 38, 'not_helpful': 7, 'percentage_helpful': 84.4}
```

### **Time-based Analysis**
```python
analytics.get_questions_by_date(days=30)
→ [('2024-04-02', 12), ('2024-04-01', 8), ...]

analytics.get_questions_by_month()
→ [(2024, 4, 45), (2024, 3, 120), ...]
```

---

## **Lập Trình Tùy Chỉnh**

### **Sử dụng ETL để log dữ liệu**

```python
from src.data_warehouse import DataWarehouseETL

etl = DataWarehouseETL()

# Log một câu hỏi
etl.log_question({
    'question_id': 'q_001',
    'question_text': 'What is diabetes?',
    'disease_name': 'Diabetes',
    'source_title': 'NIH Medical Library',
    'language': 'en',
    'retrieval_score': 8.5,
    'reranking_score': 9.2,
    'llm_model': 'gemma:2b',
    'generation_tokens': 120,
    'response_time_ms': 2300,
    'user_satisfaction': 5
})

# Cập nhật satisfaction
etl.update_question_satisfaction('q_001', satisfaction=5)

etl.close()
```

### **Sử dụng Analytics để truy vấn**

```python
from src.warehouse_queries import WarehouseAnalytics

analytics = WarehouseAnalytics()

# Lấy báo cáo tổng hợp
report = analytics.get_summary_report()

# Lấy top diseases
top_diseases = analytics.get_top_diseases(5)

# Lấy insights chi tiết
perf = analytics.get_system_performance()
print(f"Average Response Time: {perf['avg_response_time_ms']} ms")

analytics.close()
```

---

## **Best Practices**

### ✅ **Nên làm**
- Log mỗi câu hỏi vào warehouse (đã tự động)
- Chạy phân tích hàng tuần để xem trends
- Sử dụng insights để optimize RAG params
- Backup database định kỳ

### ❌ **Không nên làm**
- Sửa trực tiếp dữ liệu trong warehouse
- Drop/truncate tables mà không backup
- Chạy phân tích trên dữ liệu chưa chuẩn bị

---

## **Troubleshooting**

### **Q: Warehouse database không tạo được**
**A:** Đảm bảo thư mục `data/` tồn tại:
```bash
mkdir -p data
```

### **Q: Không có dữ liệu để phân tích**
**A:** Chạy RAG system trước để log dữ liệu:
```bash
python src/main.py
# Hỏi vài câu hỏi
```

### **Q: Muốn reset warehouse**
**A:** Xóa file database:
```bash
rm data/healthcare_warehouse.db
# Warehouse sẽ tạo lại từ đầu lần tới
```

---

## **Integration với RAG**

**Tự động:** Mỗi khi `answer_question()` được gọi:
```
answer_question(query)
  ↓
[RAG Pipeline]
  ↓
[Log to Warehouse] ← Tự động
  ↓
return result
```

**Log data:**
```python
warehouse_data = {
    'question_id': str(hash(query))[:10],
    'question_text': query,
    'disease_name': inferred_disease,
    'source_title': retrieved_docs[0].source,
    'language': detected_language,
    'retrieval_score': scores[0],
    'reranking_score': scores[1],
    'llm_model': 'gemma:2b',
    'generation_tokens': len(answer.split()),
    'response_time_ms': elapsed_time
}

warehouse_etl.log_question(warehouse_data)
```

---

## **Kết Luận**

✅ **Data Warehouse là:**
- Tách biệt từ RAG (không ảnh hưởng performance)
- Tự động logging (không cần code thêm)
- Dễ phân tích (chỉ cần chạy script)
- Scalable (SQLite đủ cho ~100k records)

📊 **Sẵn sàng cho:** Báo cáo, analytics, optimization

---

**Ngày cập nhật:** 02/04/2026  
**Phiên bản:** 1.0
