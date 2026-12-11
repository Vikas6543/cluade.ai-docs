# Preface

Large language models changed what software can do almost overnight. They can write, summarize, translate, reason over text and hold a conversation. Yet anyone who has tried to use them for real work quickly runs into the same wall: the model does not know about *your* documents, *your* products, *your* policies, or anything that happened after its training data was collected. Worse, when it does not know, it often answers confidently anyway.

Retrieval-Augmented Generation, or RAG, is the most widely used answer to that problem. Instead of hoping the model memorized the right facts, a RAG system *looks them up* at question time and hands the relevant passages to the model as context. The idea is simple. Building a RAG system that is accurate, fast, secure and trustworthy is not, and that gap is what this book is about.

We use LangChain, LangGraph and LangSmith throughout because together they form the most complete open-source toolkit for this job: hundreds of document loaders, every major embedding model and vector database, a composable expression language for pipelines, a graph runtime for agentic workflows, and first-class tracing and evaluation. The concepts, however, are universal. Once you understand why chunk size matters, how hybrid search and reranking improve recall, or how a self-correcting graph catches hallucinations, you can apply those ideas with any framework.

### Who this book is for

This book is written for developers who know basic Python and want to build real applications on top of LLMs. No prior machine-learning background is assumed. The early chapters explain every concept from first principles, with analogies and small, runnable examples. The later chapters go deep into the techniques used by production teams: query transformation, reranking, agentic and corrective RAG, knowledge graphs, multimodal retrieval, evaluation, caching, security and deployment.

Experienced practitioners can skim Part I and jump straight to the chapters they need; each chapter is designed to stand on its own while building on a shared vocabulary.

### What you will build

By the end of the book you will have built, step by step: a minimal question-answering pipeline in a dozen lines of code; a document assistant with sources and streaming; a conversational assistant with memory; an agent that decides when and how to retrieve; a self-correcting RAG graph with web-search fallback; an evaluation suite that catches regressions; and, in the capstone, a complete enterprise knowledge assistant with an ingestion pipeline, hybrid retrieval, reranking, citations, an API and a deployment checklist.

### A note on versions

The examples target LangChain 1.x and LangGraph 1.x, the stable releases that reorganized the library around a smaller core, a standard agent API and LangGraph as the runtime. Older chain classes such as `RetrievalQA` and `ConversationalRetrievalChain` still exist in the `langchain-classic` package, and we point them out where you are likely to meet them in older code. Model names, prices and package versions change quickly; when in doubt, check the official documentation at https://docs.langchain.com and pin your dependencies.

# How to Use This Book

The book is organized into five parts that take you from first principles to production systems, followed by reference appendices.

| Part | Chapters | Focus |
|---|---|---|
| I - Foundations | 1-4 | LLMs, why RAG, setup, LangChain core concepts |
| II - Building Blocks | 5-10 | Loaders, chunking, embeddings, vector stores, retrievers, first app |
| III - Intermediate RAG | 11-14 | Prompting, conversation, advanced retrieval, routing |
| IV - Advanced RAG | 15-19 | Agentic RAG, self-correction, GraphRAG, multimodal, evaluation |
| V - Production | 20-22 | Performance, deployment, security, capstone project |
| Appendices | A-D | Cheat sheet, glossary, troubleshooting, further learning |

### Suggested learning paths

- **Complete beginner:** read Parts I and II in order and type out every example. Chapter 10 is your first milestone.
- **Already built a basic RAG app:** skim Chapters 2 and 4, then focus on Parts III and IV.
- **Shipping to production:** read Chapters 13, 16, 19, 20 and 21, then work through the capstone in Chapter 22.

### Conventions

Code appears in shaded blocks labeled by language. Terminal commands are labeled TERMINAL. Inline identifiers such as `RecursiveCharacterTextSplitter` use a monospaced font. Flow diagrams show how data moves through a pipeline from left to right and top to bottom. Throughout the text you will find highlighted boxes:

> [!KEY]
> Key concepts that the rest of the book builds on.

> [!TIP]
> Practical advice from real-world RAG projects.

> [!WARNING]
> Common pitfalls, security issues and mistakes that are expensive to discover in production.

> [!NOTE]
> Background details, version notes and side remarks.

> [!ANALOGY]
> Everyday comparisons that make abstract ideas intuitive.

Every chapter ends with a summary and a set of exercises. The exercises are where the learning happens: modify the examples, break them, measure them and fix them.
