# Appendix B: Glossary

This glossary defines the terms used throughout the book. Entries are alphabetical within each letter group. Where a term has a specific meaning in LangChain or LangGraph, that meaning is given; chapter references point to where the concept is covered in depth.

## B.1 A-C

- **Access control list (ACL)** - The set of users or groups permitted to read a document. In RAG, ACLs are stored as chunk metadata and enforced as retrieval filters (Chapter 21).
- **Adaptive RAG** - A pattern that routes each question to a different strategy (no retrieval, single retrieval, iterative retrieval, web search) based on its estimated complexity (Chapter 16).
- **Agent** - An LLM-driven system that decides which actions (tool calls) to take, observes results, and repeats until it can answer. In LangChain 1.x, built with `create_agent` (Chapter 15).
- **Agentic RAG** - RAG in which an agent decides whether, when and how to retrieve, often with grading and query rewriting loops (Chapter 15).
- **ANN (approximate nearest neighbor)** - Search algorithms that find vectors close to a query vector much faster than exhaustive search, at the cost of occasionally missing the exact nearest ones. HNSW and IVF are ANN methods (Chapter 8).
- **Answer relevancy** - An evaluation metric measuring whether an answer actually addresses the question asked, regardless of correctness (Chapter 19).
- **Async** - Asynchronous execution with Python's `asyncio`, exposed in LangChain via `ainvoke`, `abatch`, `astream` and friends; essential for concurrent I/O-bound workloads (Chapter 20).
- **Batching** - Processing several inputs in one call or in controlled parallel, via `.batch()` or provider batch endpoints, to reduce overhead (Chapter 20).
- **BM25** - A classic keyword-based ranking function that scores documents by term frequency and inverse document frequency with length normalization. The standard sparse baseline (Chapter 9).
- **Bi-encoder** - A model that embeds the query and the document independently into vectors, enabling precomputed document embeddings and fast vector search. Contrast with cross-encoder.
- **Callback** - A hook that receives events (start, end, token, error) from LangChain components; used for logging, streaming and tracing.
- **Checkpointer** - A LangGraph component that saves graph state after each step, enabling memory across turns, resumption and human-in-the-loop. Examples: `InMemorySaver`, `PostgresSaver` (Chapter 12).
- **Chunk** - A piece of a document produced by a text splitter; the unit that is embedded, indexed and retrieved (Chapter 6).
- **Chunk overlap** - The number of characters or tokens repeated between consecutive chunks so that information spanning a boundary is not lost.
- **Citation** - A reference in a generated answer pointing to the source chunk or document that supports a claim, for example `[2]` (Chapter 11).
- **ColBERT** - A late-interaction retrieval model that keeps one vector per token and scores documents by matching query tokens to their most similar document tokens. More precise than single-vector embeddings, at higher storage cost.
- **ColPali** - A retrieval approach that embeds images of document pages directly with a vision-language model, using ColBERT-style late interaction, avoiding text extraction (Chapter 18).
- **Context precision** - The proportion of retrieved chunks that are relevant to the question; penalizes noisy retrieval (Chapter 19).
- **Context recall** - The proportion of information needed for the reference answer that is present in the retrieved chunks (Chapter 19).
- **Context window** - The maximum number of tokens a model can process in a single request, including both prompt and output.
- **Contextual compression** - Post-processing retrieved documents to keep only the parts relevant to the query, through extraction, filtering or reranking (Chapter 13).
- **Contextual retrieval** - Prepending an LLM-generated summary of a chunk's place in its document to the chunk before embedding and BM25 indexing, so chunks carry their context (Chapter 13).
- **Corrective RAG (CRAG)** - A pattern that grades retrieved documents and, when they are inadequate, corrects course by rewriting the query or falling back to web search (Chapter 16).
- **Cosine similarity** - Similarity between two vectors measured by the cosine of the angle between them; ranges from -1 to 1 and ignores vector length (Chapter 7).
- **Cross-encoder** - A model that reads the query and a document together and outputs a relevance score. Too slow for searching a whole corpus but excellent for reranking a short list.

## B.2 D-H

- **Dense retrieval** - Retrieval using dense embedding vectors and nearest-neighbor search; captures meaning and paraphrase. Contrast with sparse retrieval.
- **Document (LangChain)** - The `Document` class with `page_content` (text), `metadata` (dict) and an optional `id`; the common currency of loaders, splitters, vector stores and retrievers (Chapter 5).
- **Document loader** - A component that reads a source (PDF, web page, database, API) and returns `Document` objects (Chapter 5).
- **Dot product** - A similarity measure equal to the sum of element-wise products of two vectors; equals cosine similarity for normalized vectors.
- **Embedding** - A fixed-length vector of numbers representing the meaning of text (or an image), such that similar meanings map to nearby vectors (Chapter 7).
- **Embedding model** - A model that produces embeddings, such as `text-embedding-3-small` or `BAAI/bge-small-en-v1.5`.
- **Euclidean (L2) distance** - The straight-line distance between two vectors; smaller means more similar.
- **Faithfulness** - An evaluation metric measuring whether every claim in an answer is supported by the retrieved context; the main metric for hallucination in RAG (Chapter 19).
- **Few-shot prompting** - Including a small number of worked examples in a prompt to show the model the desired behaviour or format.
- **Fine-tuning** - Further training a pretrained model on task-specific data to change its behaviour or style. Complementary to RAG, which changes the model's available knowledge at query time (Chapter 1).
- **Grader** - An LLM call, usually with structured output, that judges something about the pipeline: document relevance, answer groundedness, or answer usefulness (Chapter 16).
- **GraphRAG** - RAG over a knowledge graph built from the corpus; includes Microsoft's approach of community detection and community summaries for global questions (Chapter 17).
- **Grounding** - Constraining a model to base its answer on provided sources rather than its parametric knowledge.
- **Guardrails** - Checks around a model that enforce policy on inputs and outputs: topic scope, safety, PII, groundedness, format (Chapter 21).
- **Hallucination** - Model output that is fluent but not supported by facts or the provided sources.
- **HNSW (Hierarchical Navigable Small World)** - A graph-based ANN index offering high recall and low latency; the default in many vector databases (Chapter 8).
- **Human-in-the-loop (HITL)** - Pausing a workflow for a person to approve, edit or reject an action, implemented with `interrupt()` in LangGraph or `HumanInTheLoopMiddleware` (Chapter 15).
- **Hybrid search** - Combining sparse (keyword) and dense (vector) retrieval and fusing their results, typically with Reciprocal Rank Fusion (Chapter 9).
- **HyDE (Hypothetical Document Embeddings)** - Generating a hypothetical answer to the question with an LLM and searching with its embedding instead of the question's (Chapter 13).

## B.3 I-M

- **Indexing** - The offline phase of RAG: loading, splitting, embedding and storing documents so they can be retrieved (Chapter 2).
- **Indexing API** - LangChain's `index()` function, which uses a record manager to skip unchanged documents and delete stale ones when syncing a vector store (Chapter 20).
- **Ingestion pipeline** - The end-to-end process that moves documents from source systems into the index, including parsing, cleaning, metadata, chunking and embedding.
- **IVF (Inverted File index)** - An ANN index that clusters vectors and searches only the clusters nearest the query.
- **Knowledge cutoff** - The date after which a model has no training data; one of the core reasons for RAG (Chapter 1).
- **Knowledge graph** - A graph of entities (nodes) and relationships (edges), often extracted from text with an LLM (Chapter 17).
- **LangChain** - An open-source framework of abstractions and integrations for building LLM applications: models, prompts, retrievers, tools, agents.
- **LangGraph** - A library for building stateful, multi-step LLM applications as graphs of nodes and edges, with persistence, streaming and human-in-the-loop support.
- **LangGraph Server** - The runtime for deploying LangGraph applications as APIs with threads, runs and streaming; offered as a managed service through LangSmith Deployment (Chapter 21).
- **LangSmith** - LangChain's platform for tracing, debugging, evaluating and monitoring LLM applications (Chapters 3 and 19).
- **Latency budget** - An allocation of acceptable response time across pipeline stages (Chapter 20).
- **LCEL (LangChain Expression Language)** - The declarative way to compose Runnables with the pipe operator, as in `prompt | model | parser` (Chapter 4).
- **LLM-as-judge** - Using an LLM, guided by a rubric, to grade outputs of another LLM system for qualities such as correctness or faithfulness (Chapter 19).
- **Long context** - Using models with very large context windows to process whole documents directly, as an alternative or complement to retrieval (Chapter 20).
- **Lost in the middle** - The observed tendency of LLMs to use information at the beginning and end of a long context better than information in the middle (Chapter 11).
- **Metadata filtering** - Restricting a vector search to documents whose metadata satisfies conditions, such as department, date or access group (Chapter 8).
- **Middleware (agents)** - In LangChain 1.x, components that hook into the `create_agent` loop (before and after model calls, around tool calls) to add behaviour such as summarization, PII handling or limits.
- **MMR (Maximal Marginal Relevance)** - A retrieval strategy that balances relevance to the query with diversity among results, reducing redundant chunks (Chapter 9).
- **Modular RAG** - An architecture view in which RAG is assembled from interchangeable modules (routing, rewriting, retrieval, reranking, generation, verification) (Chapter 2).
- **MRR (Mean Reciprocal Rank)** - The average over queries of 1 divided by the rank of the first relevant result (Chapter 19).
- **MTEB (Massive Text Embedding Benchmark)** - A public benchmark and leaderboard comparing embedding models across many tasks, including retrieval (Chapter 7).
- **Multi-query retrieval** - Generating several reformulations of a question and merging their retrieval results to improve recall (Chapter 13).
- **Multi-vector retrieval** - Indexing several vectors per document (summaries, hypothetical questions, sub-chunks) that all point back to the full document (Chapter 13).
- **Multimodal RAG** - RAG over content that includes images, tables and charts, using multimodal models or text summaries of visual elements (Chapter 18).

## B.4 N-R

- **Naive RAG** - The basic retrieve-then-generate pipeline without query transformation, reranking or verification (Chapter 2).
- **nDCG (normalized Discounted Cumulative Gain)** - A ranking metric that rewards placing highly relevant results near the top, normalized against the ideal ranking (Chapter 19).
- **Node (LangGraph)** - A function in a graph that receives the current state and returns an update to it.
- **Output parser** - A component that converts model output into a usable format, such as a string, JSON or a Pydantic object (Chapter 4).
- **Parent document retriever** - A pattern that searches over small chunks but returns their larger parent chunks or documents to the LLM (Chapter 13).
- **PII (Personally Identifiable Information)** - Data that identifies a person, such as names, emails, phone numbers or ID numbers; must be handled according to privacy law and policy (Chapter 21).
- **Precision@k** - The fraction of the top-k retrieved results that are relevant.
- **Prompt caching** - Provider-side reuse of computation for a repeated prompt prefix, reducing cost and latency (Chapter 20).
- **Prompt injection** - An attack that smuggles instructions into a model's input. Direct injection comes from the user; indirect injection comes from retrieved content (Chapter 21).
- **Prompt template** - A reusable prompt with placeholders, such as `ChatPromptTemplate`, filled at runtime (Chapter 4).
- **Quantization (vectors)** - Compressing embedding vectors (for example to int8 or binary) to cut memory and speed up search, usually with rescoring (Chapter 20).
- **Query construction** - Translating a natural-language question into a structured query: metadata filters, SQL or Cypher (Chapter 14).
- **Query decomposition** - Splitting a complex question into sub-questions that are retrieved and answered separately before combining (Chapter 13).
- **Query rewriting** - Reformulating a user question to improve retrieval, for example by making a follow-up standalone or expanding terms (Chapters 12 and 13).
- **RAG (Retrieval-Augmented Generation)** - Supplying an LLM with relevant information retrieved from an external knowledge source at query time so that it generates grounded answers (Chapter 1).
- **RAG-Fusion** - Multi-query retrieval combined with Reciprocal Rank Fusion of the result lists (Chapter 13).
- **RAGAS** - An open-source library of RAG evaluation metrics such as faithfulness, answer relevancy, context precision and context recall (Chapter 19).
- **RAPTOR** - A technique that recursively clusters and summarizes chunks into a tree, enabling retrieval at multiple levels of abstraction.
- **ReAct** - A prompting pattern that interleaves reasoning and acting (tool calls); the conceptual basis of most tool-calling agents (Chapter 15).
- **Recall@k** - The fraction of all relevant documents that appear in the top-k results (Chapter 19).
- **Reciprocal Rank Fusion (RRF)** - A method for merging ranked lists by summing 1/(k + rank) for each document across lists; robust and needs no score calibration (Chapter 9).
- **Record manager** - A store that tracks hashes and source IDs of documents written to a vector store, used by the Indexing API (Chapter 20).
- **Reducer (LangGraph)** - A function that defines how a node's update is merged into a state key, such as `add_messages` appending to a message list.
- **Reranking** - Re-scoring an initial candidate list with a more accurate (and more expensive) model, such as a cross-encoder or Cohere Rerank (Chapter 13).
- **Retriever** - A LangChain Runnable that takes a query string and returns a list of relevant `Document` objects (Chapter 9).
- **Routing** - Sending a question to the most appropriate data source, prompt or pipeline, using logic, an LLM classifier or embedding similarity (Chapter 14).
- **Runnable** - The core LangChain interface implemented by models, prompts, retrievers, parsers and chains, providing `invoke`, `batch`, `stream` and their async versions (Chapter 4).

## B.5 S-Z

- **Self-query retrieval** - Using an LLM to extract metadata filters and a semantic query from a natural-language question (Chapter 14).
- **Self-RAG** - A framework in which the model reflects on whether to retrieve, whether retrieved passages are relevant and whether its output is supported (Chapter 16).
- **Semantic cache** - A cache keyed by the meaning of a question (via embeddings) rather than its exact text (Chapter 20).
- **Semantic chunking** - Splitting text where the meaning shifts, detected by embedding similarity between adjacent sentences (Chapter 6).
- **Sparse retrieval** - Retrieval based on sparse term-weight vectors, such as BM25 or learned sparse models like SPLADE; strong on exact terms, names and codes.
- **State (LangGraph)** - The shared data structure, usually a `TypedDict`, passed between and updated by graph nodes.
- **StateGraph** - The LangGraph class used to define a graph of nodes and edges over a typed state.
- **Step-back prompting** - Asking a more general "step-back" question to retrieve background principles before answering a specific question (Chapter 13).
- **Streaming** - Sending output incrementally as it is generated, improving perceived latency (Chapters 10 and 20).
- **Structured output** - Constraining model output to a schema (JSON or Pydantic), in LangChain via `with_structured_output` (Chapter 4).
- **System prompt** - The instruction message that sets a model's role, rules and output format.
- **Temperature** - A sampling parameter controlling randomness; RAG answers usually use 0 to 0.2.
- **Text splitter** - A component that divides documents into chunks according to size and separators or structure (Chapter 6).
- **Text-to-SQL** - Generating SQL from a natural-language question to answer it from a relational database (Chapter 14).
- **Thread (LangGraph)** - A conversation or session identified by a `thread_id`, whose state is persisted by a checkpointer.
- **Time to first token (TTFT)** - The delay between sending a request and receiving the first streamed token (Chapter 20).
- **Token** - The unit of text processed by a model, roughly three quarters of an English word on average; used for context limits and billing.
- **Tool** - A function an LLM can call, described by a name, a description and an argument schema; defined in LangChain with the `@tool` decorator (Chapter 15).
- **Top-k** - The number of highest-scoring results returned by a search.
- **Tracing** - Recording the inputs, outputs, timing and metadata of every step in an LLM application, for example in LangSmith (Chapter 3).
- **Vector database** - A database specialized in storing vectors and performing fast similarity search with metadata filtering, such as Qdrant, Pinecone, Weaviate or Milvus (Chapter 8).
- **Vector store (LangChain)** - The LangChain interface over a vector database, offering `add_documents`, `similarity_search`, `delete` and `as_retriever` (Chapter 8).
- **Web search fallback** - Retrieving from the web (for example with Tavily) when the internal knowledge base lacks relevant documents (Chapter 16).
- **Zero-shot** - Asking a model to perform a task with instructions only, without examples.
