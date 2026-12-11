# Appendix A: LangChain RAG Cheat Sheet

This appendix is a compact reference for the code you will write most often when building RAG systems with LangChain 1.x and LangGraph 1.x. It favours the modern APIs used throughout the book and notes where legacy helpers now live in `langchain-classic`. Snippets assume `OPENAI_API_KEY` (and any other provider keys) are set in the environment.

## A.1 Installation

```bash
# Core
pip install -U langchain langchain-core langchain-text-splitters
pip install -U langchain-community      # community loaders, retrievers, caches
pip install -U langgraph langsmith

# Providers (pick what you use)
pip install -U langchain-openai langchain-anthropic langchain-ollama
pip install -U langchain-huggingface langchain-cohere

# Vector stores
pip install -U langchain-chroma langchain-qdrant langchain-postgres
pip install -U faiss-cpu langchain-pinecone

# Legacy chains and retrievers (RetrievalQA, MultiQueryRetriever, ...)
pip install -U langchain-classic

# Useful extras
pip install -U pypdf rank_bm25 flashrank tiktoken python-dotenv
```

| Package | Contains |
|---|---|
| `langchain-core` | Base abstractions, LCEL, prompts, messages, InMemoryVectorStore |
| `langchain` | `init_chat_model`, `create_agent`, middleware |
| `langchain-text-splitters` | All text splitters |
| `langchain-community` | Community loaders, BM25, FAISS wrapper, caches |
| `langchain-classic` | Legacy chains and retrievers from 0.x |
| `langgraph` | StateGraph, checkpointers, interrupts |
| `langsmith` | Tracing, datasets, evaluation |

## A.2 Environment Variables

```bash
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
COHERE_API_KEY=...
TAVILY_API_KEY=tvly-...
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=my-rag-app
```

```python
from dotenv import load_dotenv

load_dotenv()  # read .env into os.environ
```

## A.3 Import Map

```python
# Models and embeddings
from langchain.chat_models import init_chat_model
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_anthropic import ChatAnthropic
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings

# Core building blocks
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import (
    RunnableLambda,
    RunnableParallel,
    RunnablePassthrough,
)
from langchain_core.tools import tool

# Loading, splitting, storing
from langchain_community.document_loaders import PyPDFLoader, WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.vectorstores import InMemoryVectorStore

# Retrieval
from langchain_community.retrievers import BM25Retriever
from langchain_community.document_compressors import FlashrankRerank
from langchain_cohere import CohereRerank
from langchain_classic.retrievers import (          # legacy helpers
    ContextualCompressionRetriever,
    EnsembleRetriever,
)
from langchain_classic.retrievers.multi_query import MultiQueryRetriever

# Agents and graphs
from langchain.agents import create_agent
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.checkpoint.memory import InMemorySaver

# Indexing and caching
from langchain_core.indexing import index
from langchain_classic.indexes import SQLRecordManager
from langchain_core.globals import set_llm_cache
```

## A.4 Models and Embeddings

```python
from langchain.chat_models import init_chat_model
from langchain_openai import OpenAIEmbeddings

llm = init_chat_model("openai:gpt-4o-mini", temperature=0)
# Alternatives:
# init_chat_model("anthropic:claude-sonnet-4-5")
# init_chat_model("ollama:llama3.1")

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vector = embeddings.embed_query("hello world")          # list[float]
vectors = embeddings.embed_documents(["a", "b", "c"])   # list[list[float]]
```

```python
# Local, free embeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaEmbeddings

hf = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
ollama = OllamaEmbeddings(model="nomic-embed-text")
```

```python
# Structured output
from pydantic import BaseModel, Field


class Answer(BaseModel):
    answer: str
    confidence: float = Field(ge=0, le=1)


structured = llm.with_structured_output(Answer)
result = structured.invoke("What is RAG? Rate your confidence.")
```

## A.5 Loading and Splitting

```python
from langchain_community.document_loaders import (
    DirectoryLoader,
    PyPDFLoader,
    TextLoader,
    WebBaseLoader,
)

pdf_docs = PyPDFLoader("report.pdf").load()            # one doc per page
web_docs = WebBaseLoader("https://example.com").load()
md_docs = DirectoryLoader("docs/", glob="**/*.md", loader_cls=TextLoader).load()

for doc in PyPDFLoader("big.pdf").lazy_load():         # stream large files
    process(doc)
```

```python
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
chunks = splitter.split_documents(docs)

# Token-based sizing
tok_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="o200k_base", chunk_size=400, chunk_overlap=50
)

# Split Markdown by headers (header text goes into metadata)
md_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "h1"), ("##", "h2")]
)
sections = md_splitter.split_text(markdown_text)
```

| Content | Recommended splitter | Typical size |
|---|---|---|
| General prose | `RecursiveCharacterTextSplitter` | 500-1000 chars |
| Token-sensitive | `.from_tiktoken_encoder(...)` | 200-500 tokens |
| Markdown | `MarkdownHeaderTextSplitter` + recursive | By section |
| HTML | `HTMLHeaderTextSplitter` | By section |
| Code | `RecursiveCharacterTextSplitter.from_language(...)` | Per function |
| Meaning-based | `SemanticChunker` (langchain_experimental) | Variable |

## A.6 Vector Stores

```python
from langchain_core.vectorstores import InMemoryVectorStore

store = InMemoryVectorStore(embeddings)
ids = store.add_documents(chunks)
hits = store.similarity_search("query", k=4)
scored = store.similarity_search_with_score("query", k=4)
store.delete(ids=[ids[0]])
```

```python
# Chroma (persistent, local)
from langchain_chroma import Chroma

chroma = Chroma(
    collection_name="docs",
    embedding_function=embeddings,
    persist_directory="./chroma_db",
)
chroma.add_documents(chunks)
chroma.similarity_search("query", k=4, filter={"source": "handbook.pdf"})
```

```python
# FAISS (in-process, fast)
from langchain_community.vectorstores import FAISS

faiss_store = FAISS.from_documents(chunks, embeddings)
faiss_store.save_local("faiss_index")
faiss_store = FAISS.load_local(
    "faiss_index", embeddings, allow_dangerous_deserialization=True
)
```

```python
# Qdrant (server; supports hybrid dense + sparse)
from langchain_qdrant import FastEmbedSparse, QdrantVectorStore, RetrievalMode

qdrant = QdrantVectorStore.from_documents(
    chunks,
    embedding=embeddings,
    sparse_embedding=FastEmbedSparse(model_name="Qdrant/bm25"),
    retrieval_mode=RetrievalMode.HYBRID,
    url="http://localhost:6333",
    collection_name="docs",
)
```

```python
# PGVector (Postgres)
from langchain_postgres import PGVector

pg = PGVector(
    embeddings=embeddings,
    collection_name="docs",
    connection="postgresql+psycopg://user:pass@localhost:5432/rag",
    use_jsonb=True,
)
pg.similarity_search("query", k=4, filter={"department": {"$eq": "hr"}})
```

| Store | Best for | Hybrid | Persistence |
|---|---|---|---|
| InMemoryVectorStore | Tests, demos | No | No |
| FAISS | Local, large, fast | No (combine BM25) | Files |
| Chroma | Local apps, prototypes | Limited | Local dir / server |
| Qdrant | Production, filters | Yes | Server / cloud |
| PGVector | Existing Postgres | Via SQL full-text | Postgres |
| Pinecone | Managed serverless | Yes (sparse-dense) | Cloud |

## A.7 Retrievers

```python
retriever = store.as_retriever(search_kwargs={"k": 4})

mmr = store.as_retriever(
    search_type="mmr", search_kwargs={"k": 4, "fetch_k": 20, "lambda_mult": 0.5}
)

threshold = store.as_retriever(
    search_type="similarity_score_threshold",
    search_kwargs={"score_threshold": 0.75, "k": 8},
)

docs = retriever.invoke("How do I reset my password?")
```

| search_type | Behaviour | Key kwargs |
|---|---|---|
| `"similarity"` | Top-k nearest | `k`, `filter` |
| `"mmr"` | Relevant and diverse | `k`, `fetch_k`, `lambda_mult` |
| `"similarity_score_threshold"` | Only above a score | `score_threshold`, `k` |

```python
# Hybrid: BM25 + vector with Reciprocal Rank Fusion
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever

bm25 = BM25Retriever.from_documents(chunks, k=5)
hybrid = EnsembleRetriever(
    retrievers=[bm25, store.as_retriever(search_kwargs={"k": 5})],
    weights=[0.4, 0.6],
)
```

```python
# Custom retriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever


class KeywordRetriever(BaseRetriever):
    documents: list[Document]
    k: int = 3

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        q = query.lower()
        hits = [d for d in self.documents if q in d.page_content.lower()]
        return hits[: self.k]
```

## A.8 The Canonical LCEL RAG Chain

```python
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Answer using only the context. If it is not there, say you don't know. "
     "Cite sources as [n].\n\nContext:\n{context}"),
    ("human", "{question}"),
])


def format_docs(docs):
    return "\n\n".join(
        f"[{i}] ({d.metadata.get('source', '?')})\n{d.page_content}"
        for i, d in enumerate(docs, start=1)
    )


rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

answer = rag_chain.invoke("What is the refund policy?")
for token in rag_chain.stream("What is the refund policy?"):
    print(token, end="", flush=True)
```

```python
# Return the sources along with the answer
from langchain_core.runnables import RunnableParallel

answer_chain = (
    RunnablePassthrough.assign(context=lambda x: format_docs(x["docs"]))
    | prompt
    | llm
    | StrOutputParser()
)

rag_with_sources = RunnableParallel(
    docs=retriever, question=RunnablePassthrough()
).assign(answer=answer_chain)

result = rag_with_sources.invoke("What is the refund policy?")
# result["answer"], result["docs"]
```

| Method | Use |
|---|---|
| `.invoke(x)` / `.ainvoke(x)` | One input, one output |
| `.batch([x1, x2])` / `.abatch(...)` | Many inputs, parallel |
| `.stream(x)` / `.astream(x)` | Stream output chunks |
| `.astream_events(x, version="v2")` | Stream all inner events |
| `.with_retry()`, `.with_fallbacks([...])` | Reliability |
| `.with_config(run_name=..., tags=...)` | Tracing metadata |

## A.9 Conversational RAG with LangGraph

```python
from langchain_core.messages import SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph


def answer_node(state: MessagesState):
    question = state["messages"][-1].content
    docs = retriever.invoke(question)  # add query rewriting for follow-ups
    system = SystemMessage(
        "Answer from this context only:\n\n" + format_docs(docs)
    )
    return {"messages": [llm.invoke([system, *state["messages"]])]}


builder = StateGraph(MessagesState)
builder.add_node("answer", answer_node)
builder.add_edge(START, "answer")
builder.add_edge("answer", END)
graph = builder.compile(checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "user-42"}}
graph.invoke({"messages": [("user", "What is the PTO policy?")]}, config)
graph.invoke({"messages": [("user", "Does it apply to interns?")]}, config)
```

## A.10 Agentic RAG with create_agent

```python
from langchain.agents import create_agent
from langchain_core.tools import tool


@tool
def search_docs(query: str) -> str:
    """Search the company knowledge base. Use for any policy question."""
    return format_docs(retriever.invoke(query))


agent = create_agent(
    "openai:gpt-4o-mini",
    tools=[search_docs],
    system_prompt="Use search_docs before answering. Cite sources as [n].",
    checkpointer=InMemorySaver(),
)

result = agent.invoke(
    {"messages": [("user", "Compare the travel and expense policies")]},
    {"configurable": {"thread_id": "t1"}},
)
print(result["messages"][-1].content)
```

| Middleware | Purpose |
|---|---|
| `SummarizationMiddleware` | Summarize long histories |
| `HumanInTheLoopMiddleware` | Approve tool calls |
| `PIIMiddleware` | Redact, mask, hash or block PII |
| `ModelCallLimitMiddleware` | Cap model calls per run |
| `ToolCallLimitMiddleware` | Cap tool calls per run |
| `ModelFallbackMiddleware` | Fall back to other models |

## A.11 Advanced Retrieval Snippets

```python
# Multi-query (legacy helper in langchain-classic)
from langchain_classic.retrievers.multi_query import MultiQueryRetriever

mq = MultiQueryRetriever.from_llm(retriever=retriever, llm=llm)
```

```python
# Reranking with a compression retriever
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_cohere import CohereRerank

reranking_retriever = ContextualCompressionRetriever(
    base_compressor=CohereRerank(model="rerank-v3.5", top_n=4),
    base_retriever=store.as_retriever(search_kwargs={"k": 20}),
)
```

```python
# Reciprocal Rank Fusion (RAG-Fusion) by hand
def rrf(result_lists: list[list[Document]], k: int = 60) -> list[Document]:
    scores, by_key = {}, {}
    for results in result_lists:
        for rank, doc in enumerate(results):
            key = doc.page_content
            by_key[key] = doc
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank + 1)
    ranked = sorted(scores, key=scores.get, reverse=True)
    return [by_key[key] for key in ranked]
```

```python
# HyDE: embed a hypothetical answer instead of the question
hyde_prompt = ChatPromptTemplate.from_template(
    "Write a short passage that answers: {question}"
)
hyde_retriever = hyde_prompt | llm | StrOutputParser() | retriever
```

| Technique | Fixes | Cost |
|---|---|---|
| Multi-query / RAG-Fusion | Vocabulary mismatch | +1 LLM call, N searches |
| HyDE | Short or abstract queries | +1 LLM call |
| Step-back | Overly specific questions | +1 LLM call |
| Decomposition | Multi-part questions | +1 LLM call, N searches |
| Reranking | Imprecise top-k | Reranker call |
| Parent document | Chunks lack context | More storage |
| Contextual retrieval | Chunks lack document context | LLM call per chunk at index |

## A.12 Incremental Indexing

```python
from langchain_classic.indexes import SQLRecordManager
from langchain_core.indexing import index

record_manager = SQLRecordManager(
    namespace="chroma/docs", db_url="sqlite:///records.db"
)
record_manager.create_schema()

stats = index(
    chunks,
    record_manager,
    chroma,
    cleanup="incremental",   # None | "incremental" | "full" | "scoped_full"
    source_id_key="source",
    key_encoder="sha256",
)
```

## A.13 Caching

```python
from langchain_community.cache import SQLiteCache
from langchain_core.caches import InMemoryCache
from langchain_core.globals import set_llm_cache

set_llm_cache(InMemoryCache())                      # per process
set_llm_cache(SQLiteCache(database_path=".cache.db"))  # persistent
```

```python
from langchain_classic.embeddings import CacheBackedEmbeddings
from langchain_classic.storage import LocalFileStore

cached = CacheBackedEmbeddings.from_bytes_store(
    embeddings,
    LocalFileStore("./emb_cache"),
    namespace=embeddings.model,
    query_embedding_cache=True,
)
```

## A.14 Streaming

```python
# LCEL tokens
async for chunk in rag_chain.astream("question"):
    print(chunk, end="")

# All events (retriever results, model tokens, ...)
async for ev in rag_chain.astream_events("question", version="v2"):
    if ev["event"] == "on_chat_model_stream":
        print(ev["data"]["chunk"].content, end="")

# LangGraph: tokens with node metadata
async for msg, meta in graph.astream(inputs, config, stream_mode="messages"):
    if meta["langgraph_node"] == "generate":
        print(msg.content, end="")
```

| LangGraph stream_mode | Yields |
|---|---|
| `"values"` | Full state after each step |
| `"updates"` | Per-node state updates |
| `"messages"` | LLM tokens plus metadata |
| `"custom"` | Data you emit from nodes |
| `"debug"` | Detailed execution events |

## A.15 Evaluation

```python
from langsmith import Client

client = Client()
dataset = client.create_dataset("rag-golden")
client.create_examples(
    dataset_id=dataset.id,
    examples=[
        {"inputs": {"question": "What is the PTO policy?"},
         "outputs": {"answer": "25 days per year."}},
    ],
)


def target(inputs: dict) -> dict:
    return {"answer": rag_chain.invoke(inputs["question"])}


def contains_answer(outputs: dict, reference_outputs: dict) -> bool:
    return reference_outputs["answer"].lower() in outputs["answer"].lower()


results = client.evaluate(
    target,
    data="rag-golden",
    evaluators=[contains_answer],
    experiment_prefix="baseline",
)
```

| Metric | Measures | Needs |
|---|---|---|
| Hit rate / recall@k | Relevant doc retrieved | Labeled relevant docs |
| MRR, nDCG | Rank quality | Labeled relevant docs |
| Faithfulness | Answer supported by context | Answer + contexts |
| Answer relevancy | Answer addresses question | Question + answer |
| Context precision | Retrieved docs are relevant | Question + contexts |
| Context recall | Contexts cover reference | Reference answer |
| Correctness | Matches reference | Reference answer |

## A.16 Legacy to Modern Migration

| Legacy (0.x) | Status in 1.x | Modern equivalent |
|---|---|---|
| `RetrievalQA` | `langchain_classic` | LCEL chain (A.8) |
| `ConversationalRetrievalChain` | `langchain_classic` | LangGraph + checkpointer (A.9) |
| `create_retrieval_chain` | `langchain_classic` | LCEL with `RunnableParallel` |
| `create_history_aware_retriever` | `langchain_classic` | Rewrite node in LangGraph |
| `ConversationBufferMemory` | `langchain_classic` | Checkpointer threads |
| `initialize_agent`, `AgentExecutor` | `langchain_classic` | `create_agent` |
| `create_react_agent` (langgraph.prebuilt) | Superseded | `langchain.agents.create_agent` |
| `LLMChain` | `langchain_classic` | LCEL pipe of prompt, model, parser |

## A.17 Default Starting Parameters

When in doubt, start here and tune with your evaluation set.

| Parameter | Starting value |
|---|---|
| Chunk size | 400-800 tokens (or ~1000 characters) |
| Chunk overlap | 10-15% of chunk size |
| Retrieve k (no reranker) | 4-6 |
| Retrieve k (with reranker) | 20-30, keep top 3-6 |
| MMR lambda_mult | 0.5 |
| RRF constant k | 60 |
| Temperature for RAG answers | 0-0.2 |
| Max query rewrites in loops | 1-2 |
| Context token budget | 2,000-6,000 tokens |
