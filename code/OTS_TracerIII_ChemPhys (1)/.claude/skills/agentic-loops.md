# Agentic Loop Patterns -- Reference

## Loop Pattern Decision Tree

```
Is the answer derivable from a single retrieval?
  YES -> Advanced RAG (not agentic)
  NO  -> Does generation require knowing in advance what to retrieve?
          YES -> FLARE (forward-looking, low-confidence spans trigger retrieval)
          NO  -> Does the question require chaining multiple retrieved facts?
                  YES -> IRCoT (interleaved CoT + retrieval) or ReAct
                        Self-correction needed? -> Self-RAG or CRAG
                  NO  -> Is corpus quality uncertain (may need web fallback)?
                          YES -> CRAG (corrective RAG)
                          NO  -> ReAct (general-purpose agentic loop)
Does the corpus need hierarchical synthesis first?
  YES -> RAPTOR (build tree, then query agentic over tree)
```

---

## 1. ReAct (Reason + Act)

Interleave reasoning traces with tool calls. Agent explicitly *thinks* about what to retrieve.

```python
from langchain.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate
from langchain.tools.retriever import create_retriever_tool
from langchain_openai import ChatOpenAI

REACT_PROMPT = PromptTemplate.from_template("""
You are a financial reasoning agent with access to a knowledge base.
Answer the question using the tools available. Think step-by-step.

Tools: {tools}

Format:
Thought: [reasoning]
Action: [tool name from {tool_names}]
Action Input: [query]
Observation: [tool result]
... (repeat as needed)
Thought: I have enough information.
Final Answer: [answer with source citations]

Question: {input}
{agent_scratchpad}
""")

llm = ChatOpenAI(model="gpt-4o", temperature=0)
retriever_tool = create_retriever_tool(retriever=rag_pipeline, name="kb_search",
    description="Search financial procedure knowledge base.")

agent = create_react_agent(llm=llm, tools=[retriever_tool], prompt=REACT_PROMPT)
executor = AgentExecutor(
    agent=agent, tools=[retriever_tool],
    max_iterations=8, max_execution_time=60,
    early_stopping_method="generate", verbose=True, handle_parsing_errors=True,
)
```

---

## 2. FLARE (Forward-Looking Active Retrieval)

Generate text token-by-token; retrieve when confidence drops below threshold.

```python
from langchain.chains import FlareChain

flare = FlareChain.from_llm(
    llm=llm, retriever=rag_pipeline,
    max_generation_len=256, min_prob=0.2,
)
result = flare.invoke("Explain the full calculation chain for the mortgage DTI ratio.")
```

**When FLARE outperforms ReAct:** long-form generation where retrieval need is discovered mid-sentence.

---

## 3. Self-RAG (Self-Reflection Tokens)

Model generates reflection tokens: `[ISREL]`, `[ISSUP]`, `[ISUSE]`, `[COMPLETE]`.

```python
SELF_RAG_PROMPT = """You are a retrieval-augmented assistant with self-reflection capability.

For each step:
1. Retrieve relevant context
2. Assess [ISREL]: Is context relevant? (yes/no)
3. Assess [ISSUP]: Does context support your statement? (fully/partially/no)
4. If ISSUP=no: reformulate query and retrieve again (max 2 retries)
5. Generate grounded statement
6. Assess [ISUSE]: Is statement useful? (5/4/3/2/1)
7. Continue until [COMPLETE]=yes

Retrieved context: {context}
Question: {question}"""

def soft_self_rag(question, retriever, llm, max_retries=2):
    context_docs = retriever.invoke(question)
    context = "\n\n".join(d.page_content for d in context_docs)
    for attempt in range(max_retries + 1):
        response = llm.invoke(SELF_RAG_PROMPT.format(context=context, question=question)).content
        if "[ISSUP]=no" in response and attempt < max_retries:
            refined_query = llm.invoke(f"Reformulate for better search: {question}").content
            new_docs = retriever.invoke(refined_query)
            context += "\n\n" + "\n\n".join(d.page_content for d in new_docs)
        else:
            return response
    return response
```

---

## 4. CRAG (Corrective RAG)

Evaluate retrieval quality; if below threshold, trigger corrective action.

```python
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

RELEVANCE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Rate relevance: CORRECT, AMBIGUOUS, or INCORRECT. Output one word."),
    ("human", "Question: {question}\n\nDocument: {document}"),
])

class RelevanceScore(BaseModel):
    score: str

def crag_retrieve(question, retriever, llm, web_search_tool):
    docs = retriever.invoke(question)
    evaluator = RELEVANCE_PROMPT | llm.with_structured_output(RelevanceScore)
    scores = [evaluator.invoke({"question": question, "document": d.page_content}).score for d in docs]

    correct_docs = [d for d, s in zip(docs, scores) if s == "CORRECT"]
    if correct_docs:
        return [d.page_content for d in correct_docs[:5]], "kb_retrieval"

    ambiguous_docs = [d for d, s in zip(docs, scores) if s == "AMBIGUOUS"]
    if ambiguous_docs:
        kb_context = [d.page_content for d in ambiguous_docs[:3]]
        web_results = web_search_tool.invoke(question)
        return kb_context + [r["content"] for r in web_results[:3]], "kb_plus_web"

    web_results = web_search_tool.invoke(question)
    return [r["content"] for r in web_results[:5]], "web_fallback"
```

---

## 5. IRCoT (Interleaved Retrieval + Chain-of-Thought)

Alternate between one CoT step and one retrieval step.

```python
from langchain_core.prompts import ChatPromptTemplate

COT_STEP_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Write ONE reasoning sentence. End with [RETRIEVE: <query>] if you need facts, "
               "or [ANSWER: <answer>] if you can conclude."),
    ("human", "Question: {question}\n\nKnown facts:\n{facts}\n\nNext step:"),
])

async def ircot(question, retriever, llm, max_hops=6):
    facts, trace = [], []
    for hop in range(max_hops):
        facts_str = "\n".join(f"[{i+1}] {f}" for i, f in enumerate(facts))
        step = llm.invoke(COT_STEP_PROMPT.format(question=question, facts=facts_str)).content.strip()
        trace.append(step)
        if "[ANSWER:" in step:
            return step.split("[ANSWER:")[1].rstrip("]").strip(), trace
        if "[RETRIEVE:" in step:
            query = step.split("[RETRIEVE:")[1].rstrip("]").strip()
            docs = retriever.invoke(query)
            facts.extend(d.page_content for d in docs[:3])
            trace.append(f"  -> Retrieved {min(3, len(docs))} facts for: '{query}'")
    return llm.invoke(f"Based on:\n{chr(10).join(facts)}\n\nAnswer: {question}").content, trace
```

---

## Cognitive Loop Protocols (Tracer III)

### DEEP RESEARCH Loop
```python
async def deep_research_loop(research_question, corpus_retriever, web_tool, llm, sub_questions=5, confidence_threshold=0.8):
    sub_qs = json.loads(llm.invoke(f"Decompose into {sub_questions} sub-questions: {research_question}").content)
    evidence = {}
    for sq in sub_qs:
        kb_docs = corpus_retriever.invoke(sq)
        web_docs = web_tool.invoke(sq)
        evidence[sq] = [d.page_content for d in kb_docs[:3]] + [r["content"] for r in web_docs[:2]]
    synthesis = llm.invoke(f"Synthesize evidence for: {research_question}\n\n{json.dumps(evidence, indent=2)}").content
    critique = llm.invoke(f"Critique. Rate confidence 0-1.\n\n{synthesis}").content
    return {"question": research_question, "synthesis": synthesis, "critique": critique}
```

### DEEP REASON Loop (multi-hop, auditable chain)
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
    is_grounded: bool = False

    def verify_groundedness(self) -> bool:
        self.is_grounded = all(
            (hop.retrieved_facts or hop.retrieval_query is None) for hop in self.hops
        )
        return self.is_grounded
```

### DEEP PLAN Loop
```
Stage 1 -- ARCHITECT: design modules + interfaces
Stage 2 -- ADVERSARY: attack architecture for failure modes
Stage 3 -- DECOMPOSE: break into tasks with verifiable criteria
Stage 4 -- SEQUENCE: dependency-ordered execution plan
Stage 5 -- EXECUTE: implement one task at a time, verify before next
Stage 6 -- HARDEN: error handling, logging, observability, tests
```

---

## Loop Guard Checklist

- `max_iterations` set (ReAct: 8, IRCoT: 6, DEEP RESEARCH: 3 outer iterations)
- Token budget tracked per loop iteration
- Fallback defined for hitting iteration limit
- Source citations propagated to final answer
- NEVER_STATED filter active in Tracer III context
- Evaluation harness ready before production use

## Agentic RAG Evaluation Metrics

| Metric | What it measures |
|---|---|
| Hop efficiency | Minimum necessary facts per correct answer |
| Groundedness | Every intermediate claim backed by retrieved fact |
| Redundant retrievals | Same chunk retrieved twice |
| Loop convergence | Reached confident answer vs hit limit |
| Faithfulness per hop | Intermediate conclusion follows from retrieved facts |