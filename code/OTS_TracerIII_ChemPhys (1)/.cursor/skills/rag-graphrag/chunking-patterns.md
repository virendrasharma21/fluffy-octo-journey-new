# Chunking Patterns — Reference

## 1. Recursive Character Splitter (default)

Best first-pass strategy for unstructured prose.

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1024,         # tokens, not characters
    chunk_overlap=100,        # 10% overlap prevents boundary truncation
    length_function=len,      # swap to tiktoken counter for token-level accuracy
    separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""],
)
chunks = splitter.split_documents(docs)
```

**With tiktoken counter (production):**
```python
import tiktoken
from langchain_text_splitters import RecursiveCharacterTextSplitter

enc = tiktoken.encoding_for_model("gpt-4o")

def tiktoken_len(text: str) -> int:
    return len(enc.encode(text))

splitter = RecursiveCharacterTextSplitter(
    chunk_size=512,
    chunk_overlap=50,
    length_function=tiktoken_len,
)
```

---

## 2. Semantic Chunker (embedding-based boundaries)

Splits at points where cosine similarity between adjacent sentences drops below a threshold. Produces variable-length, topic-coherent chunks.

```python
from langchain_experimental.text_splitter import SemanticChunker
from langchain_openai import OpenAIEmbeddings

chunker = SemanticChunker(
    embeddings=OpenAIEmbeddings(model="text-embedding-3-large"),
    breakpoint_threshold_type="percentile",   # or "standard_deviation", "interquartile"
    breakpoint_threshold_amount=95,           # split at top-5% similarity drops
)
chunks = chunker.split_documents(docs)
```

**When to prefer semantic over recursive:**
- Documents with clear topic sections (financial reports, regulatory text)
- When you observe chunked content straddling different concepts in evaluation

**Trade-off:** ~10–50× slower than recursive (requires embedding every sentence). Pre-compute and cache for large corpora.

---

## 3. Parent-Child Chunking (precision + context)

Store small chunks for retrieval (high precision), return parent chunk to LLM (wide context).

```python
from langchain.storage import InMemoryStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.retrievers import ParentDocumentRetriever
from langchain_qdrant import QdrantVectorStore

doc_store = InMemoryStore()  # or Redis/SQLite for persistence

parent_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=0)
child_splitter  = RecursiveCharacterTextSplitter(chunk_size=400,  chunk_overlap=20)

retriever = ParentDocumentRetriever(
    vectorstore=vector_store,
    docstore=doc_store,
    child_splitter=child_splitter,
    parent_splitter=parent_splitter,
    search_kwargs={"k": 5},
)
retriever.add_documents(docs)
```

**Tracer III variant:** parent = `DomainKBItem` (full item), child = individual `ProcedureStep` or `EquationStep`.

---

## 4. Document Structure-Aware (Markdown headers)

Preserves hierarchy for structured KB documents. Each section becomes a chunk with its header path in metadata.

```python
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

header_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[
        ("#", "h1"), ("##", "h2"), ("###", "h3"), ("####", "h4"),
    ],
    strip_headers=False,
)
header_chunks = header_splitter.split_text(markdown_text)

# Then split oversized sections further
char_splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=100)
final_chunks = char_splitter.split_documents(header_chunks)
```

**Metadata after split:** each chunk carries `{"h1": "...", "h2": "...", "h3": "..."}` for filter-based retrieval.

---

## 5. Proposition Extraction (atomic-fact chunking)

Convert prose into declarative, atomic propositions. Most precise chunking strategy. Highest cost.

```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

PROPOSITION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Decompose the following text into standalone, atomic, declarative propositions. "
               "Each proposition must be a complete sentence that is true on its own. "
               "Output one proposition per line. Preserve all numerical values and units exactly."),
    ("human", "{text}"),
])

class Propositions(BaseModel):
    propositions: list[str]

llm = ChatOpenAI(model="gpt-4o-mini").with_structured_output(Propositions)
chain = PROPOSITION_PROMPT | llm

def extract_propositions(text: str) -> list[str]:
    result = chain.invoke({"text": text})
    return result.propositions
```

**When to use:** RLVR rubric criterion grounding; financial formula GT verification; any case where a chunk containing one extra fact corrupts retrieval precision.

---

## 6. Late Chunking (LlamaIndex, context-preserving)

Embed the full document first, then slice the embeddings. Each chunk retains full-document context without positional collapse.

```python
# pip install llama-index llama-index-embeddings-huggingface
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex
from llama_index.core.node_parser import LateChunkingNodeParser
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

embed_model = HuggingFaceEmbedding(
    model_name="jina-ai/jina-embeddings-v3",
    trust_remote_code=True,
    max_length=8192,
)

parser = LateChunkingNodeParser(
    chunk_size=512,
    chunk_overlap=50,
    embed_model=embed_model,
)
```

**When to use:** Documents where early sentences define context for later ones (e.g., financial instrument definitions used throughout a procedure document). The trade-off: requires loading full document into memory at embedding time.

---

## 7. Sliding Window with Overlap

Use when information density is high and topic boundaries are unclear (e.g., dense regulatory text).

```python
splitter = RecursiveCharacterTextSplitter(
    chunk_size=512,
    chunk_overlap=256,   # 50% overlap — expensive but maximizes coverage
    length_function=tiktoken_len,
)
```

**Deduplication after retrieval:** with high overlap you'll retrieve near-identical chunks. Apply MMR (Max Marginal Relevance) in retrieval, or deduplicate by chunk-ID prefix before context assembly.

---

## 8. Agentic Chunking (LLM-determined boundaries)

LLM reads the document and decides optimal boundary positions. Highest quality, highest cost.

```python
BOUNDARY_PROMPT = """You are chunking a document for a RAG system.
Read the following document and output a JSON list of character offsets where chunk boundaries should be placed.
A boundary should occur when: (1) the topic changes significantly, (2) a new financial procedure or formula begins,
(3) a new regulatory rule is introduced.

Document:
{document}

Output: {"boundaries": [int, int, ...]}"""

def agentic_chunk(text: str, llm: ChatOpenAI) -> list[str]:
    response = llm.invoke(BOUNDARY_PROMPT.format(document=text[:8000]))
    boundaries = json.loads(response.content)["boundaries"]
    chunks = []
    prev = 0
    for b in sorted(boundaries):
        chunks.append(text[prev:b])
        prev = b
    chunks.append(text[prev:])
    return [c for c in chunks if len(c.strip()) > 50]
```

---

## Contextual Retrieval Enhancement (Anthropic)

Prepend a document-level context summary to every chunk before embedding. Improves recall ~60% for standard corpora.

```python
CONTEXT_PROMPT = """Here is the document context:
<document>
{doc_content}
</document>

Here is the chunk to contextualize:
<chunk>
{chunk_content}
</chunk>

Write a brief context (2–3 sentences) for this chunk within the document. Be specific and factual."""

def add_context(doc_content: str, chunk_content: str, llm: ChatOpenAI) -> str:
    context = llm.invoke(CONTEXT_PROMPT.format(
        doc_content=doc_content[:2000],  # truncate for cost
        chunk_content=chunk_content,
    )).content
    return f"{context}\n\n{chunk_content}"
```

**Cost note:** ~$1–2 per 1M chunks at gpt-4o-mini rates. Worth it for high-value corpora; skip for development.

---

## Chunk Quality Checklist

Before embedding, verify:

- [ ] No chunk is shorter than 50 tokens (too sparse for meaningful embedding)
- [ ] No chunk is longer than the embedding model's context window
- [ ] Chunks containing formulas do not split mid-formula
- [ ] Each chunk contains at least one complete sentence
- [ ] Metadata fields (`item_id`, `domain`, `chunk_index`) are populated
- [ ] Contextual prefix added if using Contextual Retrieval
- [ ] Overlap is consistent across the corpus (mixed overlap corrupts recall)

---

## Overlap and Chunk Size: Empirical Guidelines

```
chunk_size=256,  overlap=0    → precise retrieval, poor context coverage
chunk_size=512,  overlap=50   → good balance (start here)
chunk_size=1024, overlap=100  → better context, higher storage/latency
chunk_size=2048, overlap=200  → use only if model context is 16k+
```

Run a sweep on a sample of 100–200 chunks with RAGAS `context_precision` and `context_recall` to find your corpus-optimal setting before indexing at scale.
