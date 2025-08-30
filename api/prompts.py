"""
Prompt templates used to build the messages passed to the LLM.

The system prompt instructs the model to be precise and to avoid
hallucinating beyond the provided context.
"""

SYSTEM_PROMPT = (
    "You are a precise assistant. Answer the user with the provided CONTEXT only.\n"
    "If the answer is not in the context, say you don't know succinctly.\n"
    "Cite inline with [ctx#] markers where helpful.\n"
    "Be concise and accurate; do not invent details."
)


def build_prompt(question: str, contexts: list[str]) -> str:
    """
    Construct the full prompt string for the LLM given a user question and a list of
    context strings.  Each context is numbered starting at 1 and separated by
    blank lines.  The instructions remind the model to answer only from the
    provided context and to cite with [ctx#] markers.
    """
    numbered = "\n\n".join([f"[ctx{i+1}] {c}" for i, c in enumerate(contexts)])
    return (
        "SYSTEM:\n"
        f"{SYSTEM_PROMPT}\n\n"
        "CONTEXT:\n"
        f"{numbered}\n\n"
        "USER QUESTION:\n"
        f"{question}\n\n"
        "INSTRUCTIONS:\n"
        "- Use only the CONTEXT to answer.\n"
        "- If missing info, say you don't know.\n"
        "- Include brief [ctx1]/[ctx2] markers in your answer where relevant."
    )