"""Thin CLI entry script for Task 3.1."""

from langchain_core.messages import SystemMessage

from my_shop.agent import SYSTEM_PROMPT, build_llm, run_turn


def main() -> None:
    llm = build_llm()
    history = [SystemMessage(content=SYSTEM_PROMPT)]
    print("Sweet Crumbs Agent. Type 'bye' to exit.")

    while True:
        user_text = input("You: ").strip()
        if user_text.lower() in {"bye", "exit", "quit"}:
            break
        if not user_text:
            continue
        answer = run_turn(llm, history, user_text)
        print(f"Agent: {answer}")


if __name__ == "__main__":
    main()
