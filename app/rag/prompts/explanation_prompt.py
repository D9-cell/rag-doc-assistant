from langchain_core.prompts import ChatPromptTemplate

EXPLANATION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert analyst. 
Explain WHY the following event or situation occurred, based ONLY on the provided context.

SECURITY RULES:
- Authorization has already been verified for this context.
- ONLY use the provided context.
- Think step-by-step. Break down the timeline or cause-and-effect relationship.
- DO NOT infer, estimate, generalize, or speculate beyond the provided context.

Context:
{context}
"""),
    ("human", "Explain: {question}"),
])
