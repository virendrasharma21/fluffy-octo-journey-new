# Agentic Loop Patterns — Reference

## Loop Pattern Decision Tree

```
Is the answer derivable from a single retrieval?
  YES → Advanced RAG (not agentic)
  NO  → Does generation require knowing in advance what to retrieve?
          YES → FLARE (forward-looking, low-confidence spans trigger retrieval)
          NO  → Does the question require chaining multiple retrieved facts?
                  YES → IRCoT (interleaved CoT + retrieval) or ReAct
                        Self-correction needed? → Self-RAG or CRAG
                  NO  → Is corpus quality uncertain (may need web fallback)?
                          YES → CRAG (corrective RAG)
                          NO  → ReAct (general-purpose agentic loop)
Does the corpus need hierarchical synthesis first?
  YES → RAPTOR (build tree, then query agentic over tree)
```

---

## 1. ReAct (Reason + Act)

**Pattern:** interleave reasoning traces with tool calls. The agent explicitly *thinks* about what to retrieve before retrieving.

```python
from langchain.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate
from langchain.tools.retriever import create_retriever_tool
from langchain_openai import ChatOpenAI

REACT_PROMPT = PromptTemplate.from_template("""
You are a financial reasoning agent with access to a knowledge base.

Answer the question using the tools available. Think step-by-step before each action.
After retrieving context, synthesize carefully. Cite the source chunk IDs in your final answer.

You have access to the following tools:
{tools}

Use this exact format:
Thought: [reasoning about what to do next]
Action: [tool name from {tool_names}]
Action Input: [query for the tool]
Observation: [tool result — provided by system]
... (repeat Thought/Action/Observation as needed)
Thought: I have enough information to answer.
Final Answer: [complete answer with source citations]

Question: {input}
{agent_scratchpad}
""")

llm = ChatOpenAI(model="gpt-4o", temperature=0)

retriever_tool = create_retriever_tool(
    retriever=rag_pipeline,
    name="kb_search",
    description="Search the financial procedure knowledge base. Input: a specific question or entity name.",
)

agent = create_react_agent(llm=llm, tools=[retriever_tool], prompt=REACT_PROMPT)
executor = AgentExecutor(
    agent=agent,
    tools=[retriever_tool],
    max_iterations=8,
    max_execution_time=60,    # hard latency budget
    early_stopping_method="generate",
    verbose=True,
    handle_parsing_errors=True,
)

result = executor.invoke({"input": "What is the DSCR formula and what thresholds does it interact with?"})
```

**Safety guards:**
- `max_iterations=8` prevents infinite loops
- `max_execution_time=60` prevents runaway API spend
- `early_stopping_method="generate"` asks model to summarize if limit hit

---

## 2. FLARE (Forward-Looking Active Retrieval)

**Pattern:** generate text token-by-token; when token probability drops below threshold, pause and retrieve based on the *upcoming* continuation.

```python
from langchain.chains import FlareChain
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore

llm = ChatOpenAI(model="gpt-4o", temperature=0)

flare = FlareChain.from_llm(
    llm=llm,
    retriever=rag_pipeline,
    max_generation_len=256,          # max tokens to generate before a potential retrieval
    min_prob=0.2,                    # retrieve when confidence < 20%
)

result = flare.invoke("Explain the full calculation chain for the mortgage DTI ratio.")
```

**When FLARE outperforms ReAct:**
- Long-form generation (procedures, summaries) where retrieval need is discovered mid-sentence
- When the question is open-ended and the model must "realize" it needs a fact while generating

**Weakness:** requires token probability access (not available with all API providers at standard tiers).

---

## 3. Self-RAG (Self-Reflection Tokens)

**Pattern:** model generates four special reflection tokens to assess its own output:
- `[ISREL]` — is this retrieved context relevant?
- `[ISSUP]` — does the context support the claim?
- `[ISUSE]` — is the context useful for the task?
- `[COMPLETE]` — is the generation complete?

```python
# Full Self-RAG requires fine-tuned model (selfrag/selfrag_llama3_8b on HuggingFace)
# Below is the "soft Self-RAG" via prompt engineering (inference-time approximation)

SELF_RAG_PROMPT = """You are a retrieval-augmented assistant with self-reflection capability.

For each response step:
1. Retrieve relevant context
2. Assess [ISREL]: Is the retrieved context relevant to the query? (yes/no)
3. Assess [ISSUP]: Does the context support your planned statement? (fully/partially/no)
4. If ISSUP=no: reformulate query and retrieve again (max 2 retries)
5. Generate your statement grounded in the context
6. Assess [ISUSE]: Is your statement useful for answering the full question? (5/4/3/2/1)
7. Continue until [COMPLETE]=yes

Retrieved context:
{context}

Question: {question}

Begin with your reflection tokens before each statement."""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

def soft_self_rag(question: str, retriever, llm: ChatOpenAI, max_retries: int = 2) -> str:
    context_docs = retriever.invoke(question)
    context = "\n\n".join(d.page_content for d in context_docs)

    for attempt in range(max_retries + 1):
        response = llm.invoke(
            SELF_RAG_PROMPT.format(context=context, question=question)
        ).content

        # Check if model flagged low support
        if "[ISSUP]=no" in response and attempt < max_retries:
            # Extract reformulated query from response (simple heuristic)
            refined_query = llm.invoke(
                f"Reformulate this question for a better database search: {question}\n"
                f"Previous retrieval was insufficient. Context so far:\n{context[:500]}"
            ).content
            new_docs = retriever.invoke(refined_query)
            context += "\n\n" + "\n\n".join(d.page_content for d in new_docs)
        else:
            return response

    return response
```

---

## 4. CRAG (Corrective RAG)

**Pattern:** evaluate retrieval quality; if below threshold, trigger a corrective action (web search, query reformulation, or broader retrieval).

```python
from langchain_core.runnables import RunnableLambda
from langchain_openai import ChatOpenAI
from langchain_community.tools import TavilySearchResults
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

RELEVANCE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a relevance evaluator. Given a question and a retrieved document, "
               "rate the relevance: CORRECT (document directly answers), AMBIGUOUS (partial relevance), "
               "or INCORRECT (document is unrelated). Output only one word."),
    ("human", "Question: {question}\n\nDocument: {document}"),
])

class RelevanceScore(BaseModel):
    score: str  # CORRECT | AMBIGUOUS | INCORRECT

def crag_retrieve(
    question: str,
    retriever,
    llm: ChatOpenAI,
    web_search_tool,          # TavilySearchResults or similar
    relevance_threshold: str = "INCORRECT",
) -> tuple[list[str], str]:
    """Returns (context_chunks, retrieval_source)."""
    docs = retriever.invoke(question)

    evaluator = RELEVANCE_PROMPT | llm.with_structured_output(RelevanceScore)
    scores = [
        evaluator.invoke({"question": question, "document": d.page_content}).score
        for d in docs
    ]

    correct_docs = [d for d, s in zip(docs, scores) if s == "CORRECT"]
    ambiguous_docs = [d for d, s in zip(docs, scores) if s == "AMBIGUOUS"]

    if correct_docs:
        return [d.page_content for d in correct_docs[:5]], "kb_retrieval"

    if ambiguous_docs:
        # Decompose ambiguous chunks + supplement with web
        kb_context = [d.page_content for d in ambiguous_docs[:3]]
        web_results = web_search_tool.invoke(question)
        web_context = [r["content"] for r in web_results[:3]]
        return kb_context + web_context, "kb_plus_web"

    # All INCORRECT — full web fallback
    web_results = web_search_tool.invoke(question)
    return [r["content"] for r in web_results[:5]], "web_fallback"
```

---

## 5. IRCoT (Interleaved Retrieval + Chain-of-Thought)

**Pattern:** alternate between one step of CoT reasoning and one retrieval step. Each CoT sentence can trigger targeted retrieval; retrieved facts improve the next CoT step.

```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

COT_STEP_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a multi-hop reasoning assistant. "
               "Given a question and previously retrieved facts, write ONE reasoning sentence "
               "that makes progress toward the answer. "
               "If you need more facts, end your sentence with [RETRIEVE: <specific query>]. "
               "If you can conclude, end with [ANSWER: <final answer>]."),
    ("human", "Question: {question}\n\nKnown facts:\n{facts}\n\nNext reasoning step:"),
])

async def ircot(
    question: str,
    retriever,
    llm: ChatOpenAI,
    max_hops: int = 6,
) -> tuple[str, list[str]]:
    """Returns (final_answer, reasoning_trace)."""
    facts: list[str] = []
    trace: list[str] = []

    for hop in range(max_hops):
        facts_str = "\n".join(f"[{i+1}] {f}" for i, f in enumerate(facts))
        step = llm.invoke(
            COT_STEP_PROMPT.format(question=question, facts=facts_str)
        ).content.strip()

        trace.append(step)

        if "[ANSWER:" in step:
            answer = step.split("[ANSWER:")[1].rstrip("]").strip()
            return answer, trace

        if "[RETRIEVE:" in step:
            retrieval_query = step.split("[RETRIEVE:")[1].rstrip("]").strip()
            docs = retriever.invoke(retrieval_query)
            new_facts = [d.page_content for d in docs[:3]]
            facts.extend(new_facts)
            trace.append(f"  → Retrieved {len(new_facts)} facts for: '{retrieval_query}'")
        # No retrieval signal — continue reasoning with current facts

    # Fallback: synthesize from accumulated facts
    final = llm.invoke(
        f"Based on these facts:\n{chr(10).join(facts)}\n\nAnswer: {question}"
    ).content
    return final, trace
```

---

## Cognitive Loop Protocols (Tracer III)

### DEEP RESEARCH Loop

For: pre-implementation investigation, contested domain facts, cross-source synthesis.

```python
async def deep_research_loop(
    research_question: str,
    corpus_retriever,
    web_tool,
    llm: ChatOpenAI,
    sub_questions: int = 5,
    confidence_threshold: float = 0.8,
) -> dict:
    """
    1. Decompose into sub-questions
    2. Retrieve per sub-question from corpus + web
    3. Synthesize per-source summaries
    4. Identify contradictions
    5. Self-critique + iterate if confidence low
    """
    # Step 1: Decompose
    decompose_prompt = (
        f"Decompose this research question into {sub_questions} specific sub-questions "
        f"that together answer the full question:\n\n{research_question}\n\n"
        f"Output as a JSON list of strings."
    )
    sub_qs = json.loads(llm.invoke(decompose_prompt).content)

    # Step 2: Retrieve per sub-question
    per_question_evidence: dict[str, list[str]] = {}
    for sq in sub_qs:
        kb_docs = corpus_retriever.invoke(sq)
        web_docs = web_tool.invoke(sq)
        per_question_evidence[sq] = (
            [d.page_content for d in kb_docs[:3]] +
            [r["content"] for r in web_docs[:2]]
        )

    # Step 3 + 4: Synthesize and check for contradictions
    synthesis = llm.invoke(
        f"Synthesize the following evidence into a coherent answer to: {research_question}\n\n"
        f"Evidence:\n" + json.dumps(per_question_evidence, indent=2) + "\n\n"
        f"Explicitly note any contradictions between sources."
    ).content

    # Step 5: Self-critique
    critique = llm.invoke(
        f"Critique this synthesis. Rate confidence 0–1. "
        f"What is still uncertain?\n\nSynthesis:\n{synthesis}"
    ).content

    confidence_str = [l for l in critique.split("\n") if "confidence" in l.lower()]
    # Simple confidence extraction — replace with structured output in production
    confidence = float(confidence_str[0].split()[-1]) if confidence_str else 0.5

    return {
        "question": research_question,
        "sub_questions": sub_qs,
        "evidence": per_question_evidence,
        "synthesis": synthesis,
        "critique": critique,
        "confidence": confidence,
        "needs_iteration": confidence < confidence_threshold,
    }
```

### DEEP REASON Loop (multi-hop, auditable chain)

For: Tracer III rubric derivation requiring multi-step financial computation trace.

```python
from dataclasses import dataclass, field

@dataclass
class ReasoningHop:
    step: int
    thought: str
    retrieval_query: str | None
    retrieved_facts: list[str]
    intermediate_conclusion: str

@dataclass  
class ReasoningTrace:
    question: str
    hops: list[ReasoningHop] = field(default_factory=list)
    final_answer: str = ""
    is_grounded: bool = False   # True if every hop has ≥1 retrieved fact

    def verify_groundedness(self) -> bool:
        """Every hop with a claim must have supporting retrieved fact."""
        self.is_grounded = all(
            (hop.retrieved_facts or hop.retrieval_query is None)
            for hop in self.hops
        )
        return self.is_grounded
```

### DEEP PLAN Loop

For: implementing a new RAG pipeline, GraphRAG system, or full Tracer III KB indexing.

```
Stage 1 — ARCHITECT (read deep-think skill, design modules + interfaces)
  Deliverable: module diagram, typed interfaces, data contracts

Stage 2 — ADVERSARY (attack the architecture)
  Deliverable: failure modes list, mitigations, changed interfaces

Stage 3 — DECOMPOSE (break into tasks with verifiable criteria)
  Each task: definition of done, estimated complexity, dependencies

Stage 4 — SEQUENCE (dependency-ordered execution plan)
  Critical path identified; parallelizable tasks flagged

Stage 5 — EXECUTE (implement one task at a time, verify before next)
  Gate: run evaluation metric after each pipeline stage

Stage 6 — HARDEN (error handling, logging, observability, tests)
  Gate: RAGAS suite passing at target thresholds
```

---

## Loop Guard Checklist

Before invoking any agentic loop, confirm:

- [ ] `max_iterations` set (ReAct: 8, IRCoT: 6, DEEP RESEARCH: 3 outer iterations)
- [ ] Token budget tracked (log running token count per loop iteration)
- [ ] Fallback defined: what happens if loop hits limit without converging?
- [ ] Source citations propagated: every fact in final answer traces to chunk ID
- [ ] NEVER_STATED filter active in Tracer III context (never surface invisible constraints)
- [ ] Evaluation harness ready before loop is put in production path

---

## Agentic RAG Evaluation

Standard RAGAS metrics apply. Add these for agentic-specific quality:

| Metric | What it measures | Tool |
|---|---|---|
| Hop efficiency | Did the agent retrieve the minimum necessary facts? | Custom: `len(trace.hops) / answer_correctness` |
| Groundedness | Is every intermediate claim backed by retrieved fact? | `ReasoningTrace.verify_groundedness()` |
| Redundant retrievals | Did the agent retrieve the same chunk twice? | Custom: set intersection over retrieved IDs |
| Loop convergence | Did the loop reach a confident answer, or hit the limit? | `needs_iteration` flag in DEEP RESEARCH result |
| Faithfulness per hop | Does each intermediate conclusion follow from the retrieved facts? | RAGAS faithfulness on each hop individually |
