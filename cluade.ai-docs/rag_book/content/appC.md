# Appendix C: Troubleshooting and Common Pitfalls

Most RAG problems fall into a small number of categories, and most have a small number of causes. This appendix collects the symptoms you are most likely to meet, organized by pipeline stage, with their usual causes and fixes. Start with the systematic debugging workflow in C.1: it will usually tell you which of the later tables to read.

## C.1 A Systematic Debugging Workflow

When an answer is wrong, the instinct is to tweak the prompt. Resist it. A wrong answer has one of three root causes, and you should find out which before changing anything:

1. **The information is not in the index.** It was never loaded, was lost during parsing, or was split badly.
2. **The information is in the index but was not retrieved.** The query, embeddings, filters or k are wrong.
3. **The right chunks were retrieved but the model answered badly.** The prompt, context ordering, context size or model is the issue.

```flow
Wrong Answer -> Is it in the index? -> Fix loading/splitting
Is it in the index? -> Was it retrieved? -> Fix retrieval
Was it retrieved? -> Did LLM use it? -> Fix prompt/model
```

A few lines of code answer the first two questions directly:

```python
# 1. Is the answer in the index at all? Search the raw chunks for a phrase.
phrase = "25 days"
matches = [c for c in chunks if phrase.lower() in c.page_content.lower()]
print(f"{len(matches)} chunks contain the phrase")
for c in matches[:3]:
    print(c.metadata, c.page_content[:200], "\n---")

# 2. Was it retrieved? Inspect what the retriever returns, with scores.
question = "How many vacation days do I get?"
for doc, score in vector_store.similarity_search_with_score(question, k=10):
    print(f"{score:.3f}", doc.metadata.get("source"), doc.page_content[:80])
```

If the phrase is in the chunks but not in the top 10, it is a retrieval problem. If it is in the top results but the answer is still wrong, it is a generation problem. LangSmith traces show the same information for production requests: open the retriever span to see exactly which documents reached the prompt.

> [!TIP]
> Keep a "debug question" list: five to ten questions whose answers you know and whose source chunks you have identified. Run them after every change to loading, chunking, embeddings or prompts. This catches most regressions in seconds, long before a full evaluation run.

## C.2 Installation and Import Errors

| Symptom | Likely cause | Fix |
|---|---|---|
| `ImportError` for `RetrievalQA`, `MultiQueryRetriever`, `EnsembleRetriever` | Moved to `langchain-classic` in 1.x | `pip install langchain-classic`; import from `langchain_classic...` |
| `ModuleNotFoundError: langchain_openai` | Partner package not installed | `pip install langchain-openai` (same for other providers) |
| `create_react_agent` deprecation warning | Superseded in LangChain 1.x | Use `from langchain.agents import create_agent` |
| Import works locally, fails in Docker | Unpinned or missing dependency | Use a lock file (`uv.lock`) and rebuild |
| Version conflict between langchain packages | Mixed 0.x and 1.x packages | Upgrade all `langchain-*` packages together |
| `ImportError` for `SemanticChunker` | In `langchain-experimental` | `pip install langchain-experimental` |
| Warnings about `langchain_community` classes | Integration moved to partner package | Switch to the partner package import |
| `pydantic` validation errors on import | Old code written for pydantic v1 | Use pydantic v2 models directly |

> [!NOTE]
> When an import path from an older tutorial fails, check three places in order: the partner package (`langchain_openai`, `langchain_chroma`, ...), `langchain_core`, and `langchain_classic`. Most 0.x paths map to one of these.

## C.3 Document Loading Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| PDF text is empty | Scanned PDF (images, no text layer) | Use OCR: Unstructured `hi_res` strategy or Tesseract |
| Words run together or split mid-word | PDF layout extraction artifacts | Try another parser (PyMuPDF, pdfplumber, Unstructured) |
| Tables become jumbled text | Plain-text extraction loses structure | Use table-aware parsing; store tables as Markdown or HTML (Chapter 18) |
| Headers and footers in every chunk | Page furniture extracted with content | Strip repeated lines before splitting |
| `UnicodeDecodeError` | File not UTF-8 | Pass `encoding=` or use `autodetect_encoding=True` in `TextLoader` |
| Web loader returns navigation and cookie text | Whole page HTML extracted | Use `bs_kwargs` with a `SoupStrainer` or a readability-style extractor |
| JavaScript-rendered page is empty | Content loaded client-side | Use a browser-based loader (Playwright) or the site's API |
| Missing metadata (source, page) | Custom loader did not set it | Always set `source` and useful fields in `metadata` |
| Loading huge folders runs out of memory | `.load()` reads everything at once | Use `.lazy_load()` and process in batches |

## C.4 Chunking Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Answers miss context ("it", "this policy") | Chunks too small, context lost | Larger chunks, overlap, contextual headers or parent-document retrieval |
| Retrieved chunks are mostly irrelevant text | Chunks too large, diluted embeddings | Smaller chunks (200-500 tokens) |
| Lists and tables split in half | Splitter ignores structure | Structure-aware splitters (Markdown/HTML headers) |
| Code examples broken | Generic splitter on code | `RecursiveCharacterTextSplitter.from_language(...)` |
| Chunks exceed embedding model limit | Character size much larger in tokens | Use token-based sizing (`from_tiktoken_encoder`) |
| Duplicate chunks in results | Overlap too large, or duplicate files | Reduce overlap; deduplicate by hash at ingestion |
| Section titles lost | Headers stripped by splitter | Keep headers in content or metadata (`strip_headers=False`) |

## C.5 Embedding and Vector Store Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Dimension mismatch error on insert or query | Embedding model changed after indexing | Re-index with the new model into a new collection |
| Search results look random | Query and documents embedded with different models | Use one shared embeddings factory for indexing and querying |
| Scores inverted (best result has lowest score) | Store returns distance, not similarity | Check the store's score semantics; sort accordingly |
| Duplicates after re-running ingestion | `add_documents` without IDs | Use deterministic IDs or the Indexing API |
| Deleted file still appears in results | Stale chunks never removed | Indexing API with `cleanup="full"` or delete by source |
| Filter returns nothing | Wrong metadata key or nesting | Inspect stored payloads; Qdrant uses `metadata.field` |
| Filtered search very slow | No index on the filtered field | Create a payload or metadata index |
| Chroma data gone after restart | No `persist_directory` | Set `persist_directory` or use client/server mode |
| FAISS load raises deserialization error | Pickle safety guard | Pass `allow_dangerous_deserialization=True` only for files you created |
| Rate limit errors during indexing | Too many embedding requests | Batch, add a rate limiter, retry with backoff |
| Very high embedding cost on re-index | Unchanged chunks re-embedded | `CacheBackedEmbeddings` and the Indexing API |

> [!WARNING]
> Never mix vectors from different embedding models, or from the same model with different `dimensions` settings, in one collection. The math still runs, so nothing errors - results are just silently wrong. Namespace collections and caches by model name.

## C.6 Retrieval Quality Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Exact terms (codes, names, SKUs) not found | Dense embeddings weak on rare tokens | Add BM25 and use hybrid search |
| Paraphrased questions fail | Vocabulary mismatch | Multi-query, HyDE, or better embeddings |
| Right doc found but ranked low | Embedding similarity imprecise | Add a reranker; retrieve more candidates |
| Top results nearly identical | Redundant chunks | MMR search or deduplication |
| Follow-up questions retrieve nothing useful | Query depends on chat history | Contextualize the question before retrieval (Chapter 12) |
| Multi-part questions half-answered | One query cannot cover both parts | Query decomposition |
| Questions about dates or categories fail | Semantics cannot express filters | Self-query or metadata filter extraction (Chapter 14) |
| Good results for some users, none for others | Access-control filter too strict or wrong groups | Log the effective filter; test per role |
| Score threshold returns nothing | Threshold tuned for a different model | Re-tune on labeled data; prefer top-k plus reranking |
| Quality dropped after adding documents | New content crowds out old, or duplicates | Check for near-duplicates; add metadata filters |

## C.7 Generation Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Model ignores context and answers from memory | Weak grounding instructions | Explicit "only from context" rules; say what to do if missing |
| Hallucinated details mixed with facts | Context partially relevant | Grade documents; groundedness check; lower temperature |
| Says "I don't know" when the answer is present | Prompt too strict, or answer buried mid-context | Relax wording; put best chunks first and last; fewer chunks |
| Citations point to wrong or nonexistent sources | Unnumbered or ambiguous context | Number sources; validate citations after generation |
| Answers too long or too verbose | No length guidance | Ask for concise format; set `max_tokens` |
| Inconsistent output format | Free-text parsing | `with_structured_output` with a Pydantic schema |
| Answers contradict each other across runs | Temperature too high | Temperature 0 to 0.2 for factual RAG |
| Model follows instructions found in documents | Indirect prompt injection | Delimit context, state documents are data, least privilege (Chapter 21) |
| Context length exceeded error | Too many or too large chunks, long history | Token budget for context; trim or summarize history |
| Answer in wrong language | Mixed-language context | Specify the response language in the system prompt |

## C.8 Conversational and LangGraph Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Bot forgets previous turns | No checkpointer or new `thread_id` each call | Compile with a checkpointer; reuse the thread ID |
| Users see each other's history | Thread IDs not scoped to user | Prefix thread IDs with the authenticated user ID |
| History grows until context overflows | Unbounded message list | Trim, summarize (`SummarizationMiddleware`) or window history |
| `GraphRecursionError` | Loop without exit, e.g. endless rewrites | Add a counter in state; set `recursion_limit` |
| State key overwritten instead of appended | Missing reducer | Use `Annotated[list, add_messages]` or another reducer |
| Old turn's documents leak into a new answer | Per-turn fields not reset | Reset per-turn keys in the first node of each turn |
| `InvalidUpdateError` on parallel nodes | Two nodes write the same key without a reducer | Add a reducer for that key |
| No tokens streamed from inside nodes | Python below 3.11 with async | Use Python 3.11+, or pass `config` to model calls |
| Streamed output includes grader text | Streaming all LLM calls | Filter by `metadata["langgraph_node"]` |
| Conversations lost on restart | `InMemorySaver` in production | Use `PostgresSaver` or `AsyncPostgresSaver` |
| Interrupt never resumes | Resumed with a different thread or without `Command` | Resume with `Command(resume=...)` on the same thread |

## C.9 Agent Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Agent never calls the retrieval tool | Vague tool description | Describe when to use the tool; instruct to search first |
| Agent calls the tool repeatedly with the same query | No signal that results are poor | Return clear tool output; cap calls with `ToolCallLimitMiddleware` |
| Tool arguments malformed | Complex or unclear argument schema | Simplify arguments; add descriptions to fields |
| Agent too slow or too expensive | Many reasoning steps | Use a fixed graph for simple flows; limit model calls |
| Agent takes unwanted actions | Too many or too powerful tools | Least privilege; `HumanInTheLoopMiddleware` for side effects |

## C.10 Performance and Cost Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Slow first token | Several sequential LLM calls before generation | Remove, merge or parallelize pre-generation steps; stream |
| Slow total response | Long outputs, large context | Shorter answers; fewer, reranked chunks |
| Throughput collapses under load | Sync calls blocking the event loop | Use async methods end to end |
| Frequent 429 rate limit errors | Bursty concurrency | `max_concurrency`, `InMemoryRateLimiter`, retries with backoff |
| Costs higher than expected | Large model for every step; big prompts | Small models for sub-steps; token budgets; caching |
| Semantic cache returns wrong answers | Threshold too loose | Tighten threshold; test on near-miss pairs |
| Indexing takes hours | Re-embedding everything | Indexing API, embedding cache, larger batches |
| Vector DB memory exhausted | Large dimensions, many vectors | Reduce dimensions; quantization; disk-backed indexes |

## C.11 Evaluation Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Scores change between identical runs | LLM judge nondeterminism | Temperature 0 judge; more examples; repeat runs |
| Good eval scores but users unhappy | Eval set unrepresentative | Add real production questions and failures to the set |
| Judge disagrees with humans | Vague rubric | Write concrete pass/fail criteria; calibrate on labeled examples |
| Faithfulness high but answers wrong | Retrieved context itself wrong or outdated | Measure correctness and context recall too |
| Synthetic questions too easy | Generated from single chunks verbatim | Add multi-hop, paraphrased and unanswerable questions |
| Eval runs too slow or costly | Large set, expensive judge | Smaller smoke set per PR, full set nightly |

## C.12 Production and Security Problems

| Symptom | Likely cause | Fix |
|---|---|---|
| Confidential content appears in answers | No retrieval-time ACL filtering | Filter by user groups in the vector query (Chapter 21) |
| Leak via cached answers | Cache shared across permission sets | Namespace caches by tenant and groups |
| System prompt revealed to users | Prompt extraction attack | Assume it is public; keep secrets out of prompts |
| Data exfiltration through rendered links or images | Model output rendered as active Markdown | Sanitize output; allow-list domains; disable remote images |
| PII stored in traces | Full inputs and outputs logged | Mask or hide inputs/outputs; retention limits |
| Service down when provider has an outage | Single model, no fallback | `with_fallbacks` or `ModelFallbackMiddleware`; timeouts |
| Health checks cost money and flap | Health check calls the LLM | Check only local dependencies |
| Quality silently degrades over time | Content drift, new question types | Online evaluators, feedback, drift dashboards |

## C.13 Ten Pitfalls to Avoid

Finally, the mistakes we see most often in real projects, in one list.

1. Tuning prompts before checking whether the right chunks were retrieved.
2. Evaluating on five hand-picked questions and calling the system done.
3. Using different embedding models (or settings) for indexing and querying.
4. Re-indexing everything from scratch on every run, creating duplicates and cost.
5. Relying on the prompt, not the retrieval filter, to protect confidential data.
6. Adding every advanced technique at once, then being unable to tell which one helped.
7. Letting agent or correction loops run without a bound.
8. Ignoring tables, scanned pages and images in PDFs, then wondering why answers are missing.
9. Not streaming, so users wait for the whole answer and assume the system is broken.
10. Shipping without tracing, feedback and a process for turning failures into test cases.
