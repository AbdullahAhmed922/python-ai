"""Builds and runs the tool-calling agent."""

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, ToolMessage

from my_shop.config import MAX_STEPS, MODEL, PROVIDER
from my_shop.tools import TOOLS

SYSTEM_PROMPT = (
    "You are a helpful business assistant. "
    "Use your tools to look up exact prices instead of guessing."
)


def _extract_text(content) -> str:
    """Return plain text whether the model replies with a string or content blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "".join(parts)
    return str(content)


def build_llm():
    """Initialize the configured chat model bound to our tool dictionary."""
    # Why: init_chat_model lets you swap PROVIDER/MODEL in .env with zero code edits.
    kwargs = {} if PROVIDER == "google_genai" else {"temperature": 0}
    llm = init_chat_model(MODEL, model_provider=PROVIDER, **kwargs)
    return llm.bind_tools(list(TOOLS.values()))


def run_turn(llm, history: list, user_text: str) -> str:
    """Run one user turn with a MAX_STEPS guard against infinite tool loops."""
    history.append(HumanMessage(content=user_text))

    for _ in range(MAX_STEPS):
        reply = llm.invoke(history)
        history.append(reply)

        if not getattr(reply, "tool_calls", None):
            return _extract_text(reply.text)

        for call in reply.tool_calls:
            name = call["name"]
            args = call["args"]
            tool_fn = TOOLS.get(name)
            output = tool_fn.invoke(args) if tool_fn else f"Unknown tool: {name}"
            print(f"  [tool] {name}({args}) -> {output}")
            history.append(ToolMessage(content=str(output), tool_call_id=call["id"]))

    return "I reached the step limit before finishing. Please try rephrasing."
