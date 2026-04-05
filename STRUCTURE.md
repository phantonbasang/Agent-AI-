# Project Structure Documentation

## Complete File Tree

```
rag-healthcare-assistant/
│
├── src/                           # Main source package
│   ├── __init__.py               # Package initialization (empty or metadata)
│   ├── config.py                 # Configuration loader (loads .env variables)
│   ├── main.py                   # Entry point - RAGHealthcareAssistant class + CLI
│   ├── data_loader.py            # DataLoader class - reads and processes CSV
│   ├── embeddings.py             # EmbeddingManager class - handles embeddings & FAISS
│   ├── retriever.py              # Retriever class - semantic search & reranking
│   ├── llm.py                    # OllamaLLM class - Ollama API integration
│   └── prompt_builder.py         # PromptBuilder class - prompt engineering
│
├── data/                          # Data directory
│   ├── medquad.csv              # INPUT: Medical Q&A dataset (22 MB, 47k pairs)
│   └── faiss_index.bin          # OUTPUT: Vector index (auto-created after first run)
│
├── models/                        # Model cache directory
│   └── [auto-populated]          # Sentence-transformers & cross-encoder models
│
├── requirements.txt              # Python package dependencies
├── .env.example                  # Configuration template (copy to .env)
├── .env                          # Configuration (create from .env.example)
├── README.md                     # Full documentation & architecture details
├── QUICKSTART.md                 # Quick setup guide
├── STRUCTURE.md                  # This file - project organization
└── test_setup.py                 # Test script to verify setup
```

---

## Module Details

### src/config.py
**Purpose**: Load environment variables and provide configuration

**Key exports**:
- `OLLAMA_MODEL` - Model name (default: gemma:2b)
- `OLLAMA_BASE_URL` - Ollama API endpoint (default: http://localhost:11434)
- `CSV_FILE_PATH` - Path to MedQuAD CSV
- `FAISS_INDEX_PATH` - Path to FAISS index
- `RETRIEVAL_TOP_K` - Number of documents to retrieve (default: 10)
- `RERANKING_TOP_K` - Number of final documents (default: 3)
- `EMBEDDING_MODEL_NAME` - Model for embeddings
- `RERANKER_MODEL_NAME` - Model for reranking
- `LOG_LEVEL` - Logging level

**Dependencies**: python-dotenv

---

### src/data_loader.py
**Purpose**: Load and process medical Q&A data from CSV

**Class**: `DataLoader`

**Methods**:
- `load()` - Load CSV file
- `get_data()` - Get loaded DataFrame
- `get_documents()` - Convert to document list (combined_text format)
- `get_statistics()` - Dataset statistics

**Input**: medquad.csv with columns:
- `question` - Medical question
- `answer` - Detailed answer
- `source` - Source (NIH, Mayo, etc.)
- `focus_area` - Medical topic/specialty

**Output**: List of document dicts with `combined_text` for embedding

**Dependencies**: pandas

---

### src/embeddings.py
**Purpose**: Create embeddings and manage FAISS index

**Class**: `EmbeddingManager`

**Methods**:
- `load_model()` - Load SentenceTransformer
- `create_embeddings(texts)` - Embed text list → numpy array
- `build_index(embeddings)` - Create FAISS index
- `save_index(path)` - Persist index to disk
- `load_index(path)` - Load index from disk
- `search(query_embedding, k)` - Search in index
- `is_index_exist(path)` - Check if index file exists

**Model**: sentence-transformers/all-MiniLM-L6-v2 (384-dim, 80 MB)

**Index type**: FAISS IndexFlatL2 (exact search with L2 distance)

**Dependencies**: sentence-transformers, faiss-cpu, torch

---

### src/retriever.py
**Purpose**: Retrieve and rerank relevant documents

**Class**: `Retriever`

**Methods**:
- `load_reranker()` - Load CrossEncoder model
- `retrieve(query, top_k)` - Get top-k docs from FAISS
- `rerank(query, documents, top_k)` - Rerank with scores
- `retrieve_and_rerank()` - Full pipeline (retrieve → rerank)
- `format_context(documents)` - Format for LLM input

**Reranker**: cross-encoder/ms-marco-MiniLM-L-6-v2

**Pipeline**:
1. Create query embedding
2. Search FAISS → top-10 docs
3. Score with CrossEncoder
4. Sort by score → top-3

**Dependencies**: transformers, sentence-transformers

---

### src/llm.py
**Purpose**: Interface with Ollama for local LLM inference

**Class**: `OllamaLLM`

**Methods**:
- `check_connection()` - Verify Ollama is running
- `check_model_available()` - Verify gemma:2b is available
- `generate(prompt, temperature, max_tokens)` - Generate response
- `generate_with_streaming(prompt)` - Streaming response

**API Endpoint**: POST `{OLLAMA_BASE_URL}/api/generate`

**Model**: gemma:2b (2 billion parameters, ~1.6 GB)

**Parameters**:
- `temperature`: 0.7 (balanced creativity)
- `max_tokens`: 500 (max response length)
- `num_predict`: same as max_tokens

**Dependencies**: requests

---

### src/prompt_builder.py
**Purpose**: Construct prompts for medical Q&A

**Class**: `PromptBuilder`

**Methods**:
- `build_prompt(query, context)` - Full prompt with system instructions
- `build_minimal_prompt(query, context)` - Lightweight prompt
- `build_qa_format_prompt(query, documents)` - Few-shot format
- `format_sources(documents)` - Format source citations
- `truncate_context(context, max_length)` - Handle long contexts

**System Prompt**: Medical assistant guidelines (avoid hallucination, cite sources)

**Dependencies**: None (uses std library)

---

### src/main.py
**Purpose**: Main RAG pipeline & interactive CLI

**Class**: `RAGHealthcareAssistant`

**Methods**:
- `setup()` - Initialize all components (data, embeddings, models)
- `answer_question(query, retrieval_k, reranking_k, verbose)` - Core pipeline

**Pipeline**:
1. Load CSV data
2. Check/create FAISS index
3. Load embedding & reranker models
4. Connect to Ollama
5. Enter interactive loop

**Input/Output**:
- Input: User question (string)
- Output: Result dict with:
  - `answer` - LLM response
  - `sources` - Retrieved document metadata
  - `sources_text` - Formatted citations
  - `retrieved_count` - Number of docs used
  - `status` - success/error

**Entry point**: `if __name__ == "__main__": main()`

**Dependencies**: All other modules

---

## Data Flow Diagram

```
User Input (Question)
        ↓
config.py (load settings)
        ↓
data_loader.py (load CSV once)
        ↓
embeddings.py (load/create index)
    ↓        ↓
create    load
embeddings  cached
    ↓        ↓
    └─→FAISS Index
        ↓
[Main Loop]
    ↓
    ├─→ embeddings.py (embed query)
    ├─→ embeddings.py (search FAISS)
    ├─→ retriever.py (rerank with CrossEncoder)
    ├─→ prompt_builder.py (format context)
    ├─→ llm.py (call Ollama)
    └─→ Output (answer + sources)
```

---

## File Sizes (Approximate)

```
Source Code:
├── src/main.py                 ~150 KB
├── src/data_loader.py          ~8 KB
├── src/embeddings.py           ~12 KB
├── src/retriever.py            ~15 KB
├── src/llm.py                  ~10 KB
├── src/prompt_builder.py       ~10 KB
├── src/config.py               ~3 KB
└── Total source code           ~210 KB

Data/Models (Auto-downloaded on first run):
├── medquad.csv                 ~22 MB (input, you provide)
├── all-MiniLM-L6-v2            ~80 MB (embedding model)
├── ms-marco-MiniLM             ~80 MB (reranker model)
├── faiss_index.bin             ~100 MB (47k embeddings × 384-dim)
└── Total                       ~280 MB

Ollama Models (You download separately):
├── gemma:2b                    ~1.6 GB

Grand Total: ~2 GB (including Ollama)
```

---

## Configuration Hierarchy

1. **Default values** (hard-coded in config.py)
2. **Environment variables** (.env file)
3. **Runtime arguments** (function parameters)

```python
# Example: How RETRIEVAL_TOP_K is resolved
# Default in config.py:
RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", 10))

# Override in .env:
RETRIEVAL_TOP_K=8

# Runtime override in main.py:
result = assistant.answer_question(query, retrieval_k=15)
# Uses: 15 (runtime) > env (8) > default (10)
```

---

## Key Dependencies Explained

| Package | Version | Purpose | Size |
|---------|---------|---------|------|
| pandas | ≥1.5.0 | CSV reading | 100 MB |
| numpy | ≥1.23.0 | Array operations | 50 MB |
| torch | ≥1.13.0 | ML backbone | 500 MB |
| sentence-transformers | ≥2.2.0 | Embeddings | 100 MB |
| faiss-cpu | ≥1.7.0 | Vector search | 30 MB |
| transformers | ≥4.25.0 | Reranker | 100 MB |
| requests | ≥2.28.0 | HTTP to Ollama | <1 MB |
| python-dotenv | ≥0.21.0 | .env parsing | <1 MB |

Total environment: ~1 GB (excluding Ollama)

---

## Execution Modes

### Mode 1: Interactive CLI
```bash
python src/main.py
# Prompts user for questions in loop
```

### Mode 2: Single Query
```python
from src.main import RAGHealthcareAssistant
assistant = RAGHealthcareAssistant()
assistant.setup()
result = assistant.answer_question("What is diabetes?")
print(result['answer'])
```

### Mode 3: Batch Processing
```python
questions = ["Q1?", "Q2?", "Q3?"]
for q in questions:
    result = assistant.answer_question(q)
    # Process result
```

### Mode 4: Testing
```bash
python test_setup.py
# Verifies all components work
```

---

## Caching Strategy

1. **Ollama Models**: Stay in Ollama's cache (~/.ollama/models)
   - `ollama list` shows what's cached

2. **HuggingFace Models**: Cached in ~/.cache/huggingface/
   - Embedding model (~80 MB)
   - Reranker model (~80 MB)

3. **FAISS Index**: Saved to `data/faiss_index.bin`
   - ~100 MB for 47k documents
   - Deleted by user = needs regeneration (5-10 min)

4. **CSV Data**: Read each startup
   - Optional: Cache in memory if repeated queries

---

## Performance Optimization Points

1. **Embedding Creation** (done once)
   - Use all-MiniLM instead of all-mpnet for speed
   - Batch processing with GPU if available

2. **FAISS Search** (per query, <2ms)
   - Already optimal

3. **Reranking** (per query, 100-200ms)
   - Depends on number of retrieved documents
   - Reduce RETRIEVAL_TOP_K if slow

4. **LLM Generation** (per query, 5-30s)
   - Bottleneck on CPU
   - Can use GPU with ollama GPU setup
   - Reduce max_tokens if speed critical

---

## Error Handling

Each module has try-except blocks with clear error messages:

- **data_loader.py**: FileNotFoundError, ValueError
- **embeddings.py**: Exception with logging
- **retriever.py**: ValueError if index not built
- **llm.py**: ConnectionError, Timeout, JSONDecodeError
- **main.py**: Graceful error with user messages

All errors logged with timestamps for debugging.

---

## Extension Points

### Add a new step to the pipeline
1. Create new module in `src/`
2. Import in `main.py`
3. Call in `answer_question()` method

### Customize the prompt
- Edit `src/prompt_builder.py` → `SYSTEM_PROMPT`

### Change LLM model
- Set `OLLAMA_MODEL=llama2` in `.env`
- Pull model: `ollama pull llama2`

### Add document filtering
- Extend `Retriever.retrieve()` with source/focus_area filters

### Add multilingual support
- Change embedding model to `distiluse-base-multilingual-cased-v1`
- Rerun embedding creation

---

## Testing Strategy

1. **Unit tests**: Test individual modules
2. **Integration tests**: Test data flow
3. **End-to-end test**: Full pipeline with real query

See `test_setup.py` for implementation.

---

## Production Deployment

For production use, consider:
1. Docker containerization
2. FastAPI wrapper for HTTP API
3. Database for caching results
4. Load balancing for Ollama
5. Monitoring & logging infrastructure
6. Document updates pipeline

See `README.md` for future work references.

---

## Getting Help

1. **Quick issues**: Check QUICKSTART.md section "Common Issues"
2. **Setup problems**: Run `python test_setup.py`
3. **Code details**: Check module docstrings
4. **Architecture**: Read this STRUCTURE.md
5. **Full docs**: See README.md

---

**Last Updated**: April 2026  
**Version**: 1.0.0
