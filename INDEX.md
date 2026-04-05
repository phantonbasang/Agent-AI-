# Project Documentation Index

## Start Here

1. **New to the project?** → Read [QUICKSTART.md](QUICKSTART.md) (5 minutes)
2. **Want full details?** → Read [README.md](README.md)
3. **Need to understand structure?** → Read [STRUCTURE.md](STRUCTURE.md)
4. **Want code examples?** → See [examples.py](examples.py)

---

## File Guide

### Documentation Files

| File | Purpose | Read Time | Audience |
|------|---------|-----------|----------|
| [QUICKSTART.md](QUICKSTART.md) | Quick setup & run instructions | 5 min | Everyone start here |
| [README.md](README.md) | Complete documentation | 15 min | Developers |
| [STRUCTURE.md](STRUCTURE.md) | Project architecture details | 10 min | Developers |
| [INDEX.md](INDEX.md) | This file - navigation guide | 5 min | Navigation |

### Configuration Files

| File | Purpose | Action |
|------|---------|--------|
| [.env.example](.env.example) | Configuration template | Copy to `.env` |
| [.env](.env) | Active configuration | Edit as needed |
| [requirements.txt](requirements.txt) | Python dependencies | `pip install -r requirements.txt` |

### Code Files

| File | Purpose | Size | Key Classes/Functions |
|------|---------|------|-----|
| [src/main.py](src/main.py) | RAG pipeline & CLI | 150 KB | `RAGHealthcareAssistant`, `main()` |
| [src/config.py](src/config.py) | Configuration loader | 3 KB | Settings constants |
| [src/data_loader.py](src/data_loader.py) | CSV data processing | 8 KB | `DataLoader` |
| [src/embeddings.py](src/embeddings.py) | FAISS index management | 12 KB | `EmbeddingManager` |
| [src/retriever.py](src/retriever.py) | Document retrieval & reranking | 15 KB | `Retriever` |
| [src/llm.py](src/llm.py) | Ollama integration | 10 KB | `OllamaLLM` |
| [src/prompt_builder.py](src/prompt_builder.py) | Prompt engineering | 10 KB | `PromptBuilder` |

### Testing & Examples

| File | Purpose |
|------|---------|
| [test_setup.py](test_setup.py) | Verify setup is correct |
| [examples.py](examples.py) | Usage code examples |

### Data Directory

| Item | Description |
|------|-------------|
| [data/medquad.csv](data/medquad.csv) | INPUT: Medical Q&A dataset (you provide) |
| data/faiss_index.bin | OUTPUT: Vector index (auto-created) |

---

## How-To Guide

### I want to...

#### Set up the project
1. Follow [QUICKSTART.md](QUICKSTART.md) - Section "5-Minute Setup"
2. Run `python test_setup.py` to verify

#### Run the RAG assistant
```bash
python src/main.py
```
See [QUICKSTART.md](QUICKSTART.md) - "Step 3: Run Assistant"

#### Use the assistant in my code
1. See examples in [examples.py](examples.py)
2. Read [README.md](README.md) - "API Reference" section

#### Understand the architecture
1. Read [STRUCTURE.md](STRUCTURE.md) - "Module Details"
2. Check data flow diagram in [STRUCTURE.md](STRUCTURE.md)

#### Fix setup problems
1. Check [QUICKSTART.md](QUICKSTART.md) - "Common Issues & Fixes"
2. Run `python test_setup.py` for diagnostics

#### Change configuration
1. Edit `.env` file
2. Read [README.md](README.md) - "Advanced Configuration"

#### Customize the system
1. Read about specific modules in [STRUCTURE.md](STRUCTURE.md)
2. The prompts are in [src/prompt_builder.py](src/prompt_builder.py)
3. LLM settings in [src/llm.py](src/llm.py)

#### Debug errors
1. Check [QUICKSTART.md](QUICKSTART.md) - "Troubleshooting"
2. Enable debug logging: `LOG_LEVEL=DEBUG` in `.env`
3. Run `python test_setup.py` for module tests

#### Deploy to production
1. Read [README.md](README.md) - "Advanced Configuration"
2. Check references in References section

---

## Quick Reference

### Command Cheat Sheet

```bash
# Setup
python -m venv venv
source venv/bin/activate              # macOS/Linux
venv\Scripts\activate                  # Windows
pip install -r requirements.txt

# Run
ollama serve                           # Terminal 1
python src/main.py                    # Terminal 2

# Test
python test_setup.py
python examples.py

# Configuration
cp .env.example .env
# Edit .env as needed
```

### Environment Variables

```env
OLLAMA_MODEL=gemma:2b
OLLAMA_BASE_URL=http://localhost:11434
RETRIEVAL_TOP_K=10
RERANKING_TOP_K=3
LOG_LEVEL=INFO
```

### Python Code Quick Start

```python
from src.main import RAGHealthcareAssistant

# Initialize
assistant = RAGHealthcareAssistant()
assistant.setup()

# Ask question
result = assistant.answer_question("What is diabetes?")
print(result['answer'])
```

---

## Document Structure Map

```
Documentation Hierarchy:
├── INDEX.md (this file)
│   ├── → QUICKSTART.md (quick start)
│   │   └── → README.md (detailed reference)
│   │       └── → STRUCTURE.md (architecture)
│   └── → Source code
│       ├── src/main.py (entry point)
│       ├── src/config.py (settings)
│       ├── src/data_loader.py (data)
│       ├── src/embeddings.py (vectors)
│       ├── src/retriever.py (search)
│       ├── src/llm.py (LLM)
│       └── src/prompt_builder.py (prompts)
```

---

## Common Questions

### Q: Where do I start?
A: [QUICKSTART.md](QUICKSTART.md) - 5 minute setup guide

### Q: The system is slow, how do I optimize?
A: [README.md](README.md) - "Performance Optimization" section

### Q: How does it work?
A: [STRUCTURE.md](STRUCTURE.md) - "Data Flow Diagram"

### Q: Can I use a different LLM?
A: [README.md](README.md) - "Advanced Configuration" + [src/llm.py](src/llm.py)

### Q: It's not working, what do I do?
A: [QUICKSTART.md](QUICKSTART.md) - "Troubleshooting" + `python test_setup.py`

### Q: Can I customize the prompts?
A: [src/prompt_builder.py](src/prompt_builder.py) - Edit `SYSTEM_PROMPT`

### Q: How do I add more data?
A: [README.md](README.md) - "Limitations & Future Work"

### Q: What are the system requirements?
A: [README.md](README.md) - "Yêu cầu hệ thống"

---

## File Statistics

```
Total Lines of Code: ~1500
Total Documentation: ~2000 lines
Total Configuration: ~50 lines

Code Distribution:
├── Main pipeline      (~350 lines)
├── Data handling      (~100 lines)
├── Embeddings & FAISS (~250 lines)
├── Retrieval & rerank (~250 lines)
├── LLM integration    (~150 lines)
├── Prompt building    (~150 lines)
├── Configuration      (~50 lines)
└── Config modules     (~100 lines)
```

---

## Technology Stack

- **Language**: Python 3.10+
- **Vector DB**: FAISS
- **Embeddings**: SentenceTransformers
- **Reranking**: CrossEncoder (Hugging Face)
- **LLM**: Ollama + gemma:2b
- **Data**: pandas
- **HTTP**: requests
- **Config**: python-dotenv

---

## Key Features

✓ Local LLM (no API keys, no internet needed)  
✓ Fast semantic search with FAISS  
✓ Document reranking for accuracy  
✓ Source citations  
✓ Full logging and error handling  
✓ Configurable pipeline  
✓ Batch processing support  
✓ Interactive CLI  
✓ Programmatic API  

---

## Next Steps

1. **Beginner**: [QUICKSTART.md](QUICKSTART.md#5-minute-setup) → `python src/main.py`
2. **Developer**: [README.md](README.md) → [STRUCTURE.md](STRUCTURE.md)
3. **Advanced**: [examples.py](examples.py) → Customize

---

## Support Resources

| Need | Resource |
|------|----------|
| Quick setup | [QUICKSTART.md](QUICKSTART.md) |
| Full docs | [README.md](README.md) |
| Architecture | [STRUCTURE.md](STRUCTURE.md) |
| Code examples | [examples.py](examples.py) |
| Troubleshoot | [test_setup.py](test_setup.py) |
| Fix issues | [QUICKSTART.md](QUICKSTART.md#common-issues--fixes) |

---

**Ready?** Start with [QUICKSTART.md](QUICKSTART.md)!

**Questions?** Check the relevant section above.

---

Last Updated: April 2026  
Version: 1.0.0
