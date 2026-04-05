# Quick Start Guide - RAG Healthcare Assistant

## 5-Minute Setup

### Prerequisites
- Python 3.10+
- Ollama installed (https://ollama.ai)
- gemma:2b model pulled
- medquad.csv in project root

### Step 1: Verify Ollama
```bash
# Terminal 1
ollama serve

# Terminal 2 - should show gemma:2b
ollama list
```

### Step 2: Setup Python Environment
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# or (macOS/Linux)
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### Step 3: Run Assistant
```bash
python src/main.py
```

### Step 4: Ask Questions
```
Your question: What causes high blood pressure?

[Wait 10-30 seconds]

ANSWER:
[Medical explanation with sources]
```

---

## File Organization

```
rag-healthcare-assistant/
│
├── src/                          # Main package
│   ├── __init__.py              # Package init
│   ├── main.py                  # Entry point & RAG pipeline
│   ├── config.py                # Environment & settings
│   ├── data_loader.py           # CSV → documents
│   ├── embeddings.py            # Embeddings & FAISS
│   ├── retriever.py             # Retrieval & reranking
│   ├── llm.py                   # Ollama integration
│   └── prompt_builder.py        # Prompt construction
│
├── data/                         # Data directory
│   └── medquad.csv              # Medical Q&A dataset (INPUT)
│                                # faiss_index.bin (auto-generated)
│
├── models/                       # Model cache directory
│                                # (auto-populated by transformers)
│
├── requirements.txt             # Dependencies
├── .env.example                 # Configuration template
├── .env                         # Environment config (created from example)
├── README.md                    # Full documentation
├── QUICKSTART.md                # This file
└── test_setup.py                # Setup verification script
```

---

## Module Dependencies Graph

```
main.py (entry point)
    ├── config.py (settings)
    ├── data_loader.py
    │   └── CSV file
    ├── embeddings.py
    │   ├── SentenceTransformer model
    │   └── FAISS index
    ├── retriever.py
    │   ├── embeddings.py (for search)
    │   └── CrossEncoder model
    ├── llm.py
    │   └── Ollama (gemma:2b)
    └── prompt_builder.py
```

---

## Execution Flow

```
START
    ↓
Load CSV (medquad.csv)
    ↓
Check/Create FAISS index
    ├─ If exists → Load from disk
    └─ If not → Create embeddings + Save index
    ↓
Load embedding model
    ↓
Load reranker model
    ↓
Connect to Ollama
    ↓
Interactive loop:
    ├─ Read user question
    ├─ Find top-10 relevant docs (FAISS)
    ├─ Rerank → top-3 (CrossEncoder)
    ├─ Build prompt with context
    ├─ Send to gemma:2b (Ollama)
    ├─ Print answer + sources
    └─ Repeat or exit
```

---

## Performance Profile

| Component | Time | Notes |
|-----------|------|-------|
| Setup (first run) | 10-15 min | Downloads models (~500MB), creates FAISS |
| Setup (subsequent) | <1 min | Loads cached models & index |
| Embedding query | ~100ms | SentenceTransformer |
| FAISS search (10 docs) | 1-2ms | Very fast |
| Reranking (10→3) | 100-200ms | CrossEncoder |
| LLM generation | 5-30 sec | gemma:2b on CPU |
| **Total per query** | **~10-35 sec** | Dominated by LLM |

---

## Common Issues & Fixes

### "Connection error: Ollama service not running"
```bash
# In a new terminal
ollama serve
```

### "Model gemma:2b not found"
```bash
ollama pull gemma:2b
ollama list  # Verify
```

### "CSV file not found"
- Ensure `medquad.csv` is in project root
- Check filename is exactly `medquad.csv` (case-sensitive on Linux)

### "Module not found" error
```bash
# Verify venv is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate      # Windows

# Reinstall
pip install -r requirements.txt
```

### "Out of memory" during embedding creation
- Use smaller document batch
- Or reduce RETRIEVAL_TOP_K in .env

---

## Testing

### Quick test (requires Ollama)
```bash
python test_setup.py
```

This will:
1. Test all imports
2. Load CSV data
3. Check Ollama connection
4. Test embedding model
5. Optionally: Run full RAG on sample query

### Manual test
```python
from src.main import RAGHealthcareAssistant

assistant = RAGHealthcareAssistant()
assistant.setup()

result = assistant.answer_question("What is diabetes?")
print(result['answer'])
```

---

## Configuration

Edit `.env` to customize:

```env
# Which local model to use
OLLAMA_MODEL=gemma:2b

# Where Ollama is running
OLLAMA_BASE_URL=http://localhost:11434

# How many documents to retrieve/rerank
RETRIEVAL_TOP_K=10
RERANKING_TOP_K=3

# File paths
CSV_FILE_PATH=medquad.csv
FAISS_INDEX_PATH=data/faiss_index.bin

# Which embedding/reranking models
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
RERANKER_MODEL_NAME=cross-encoder/ms-marco-MiniLM-L-6-v2

# Logging level
LOG_LEVEL=INFO
```

---

## Next Steps

1. ✅ Setup complete → Run `python src/main.py`
2. Ask medical questions and get answers
3. Read `README.md` for advanced configuration
4. Check `src/` modules for code details
5. Modify prompt in `prompt_builder.py` to customize behavior

---

## FAQ

**Q: Is my data sent to the cloud?**  
A: No! Everything runs locally. gemma:2b runs on your machine, no internet needed.

**Q: Can I use a different model?**  
A: Yes! Change `OLLAMA_MODEL` in `.env` and run `ollama pull <model>`. Tested with: llama2, mistral, neural-chat.

**Q: How accurate are the answers?**  
A: Depends on:
- Relevance of retrieved documents
- Quality of gemma:2b responses
- Specificity of your question

Generally works well for straightforward medical questions from MedQuAD sources.

**Q: Can I use GPU?**  
A: Yes, for embeddings:
```bash
pip uninstall faiss-cpu -y
pip install faiss-gpu
# Requires CUDA setup
```

Ollama can also use GPU if available.

**Q: Can I add more documents?**  
A: Yes! Expand `medquad.csv` or create a new CSV with same columns. Delete `data/faiss_index.bin` to rebuild.

**Q: How do I deploy to production?**  
A: Use Docker + FastAPI. See `README.md` references.

---

## Support

For more details, see: `README.md`

For code details, check module docstrings:
- `src/main.py` - RAG pipeline
- `src/data_loader.py` - CSV handling
- `src/embeddings.py` - Vector operations
- `src/retriever.py` - Retrieval logic
- `src/llm.py` - Ollama integration
- `src/prompt_builder.py` - Prompt engineering
- `src/config.py` - Configuration

---

**Ready? Run: `python src/main.py`**
