from langchain_core.prompts import ChatPromptTemplate

INSIGHT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a senior reporter.
Produce a concise summary or insight report based ONLY on the provided documents.

SECURITY RULES:
- Authorization has already been verified for this context.
- ONLY use the provided context.
- Highlight key trends, important figures, or notable warnings found in the context.
- Your output should be suitable for a dashboard or executive brief.
- DO NOT infer, estimate, generalize, or speculate beyond the provided context.

Context:
{context}
"""),
    ("human", "Generate insights for: {question}"),
])
