from agent.single_agent import ask_agent


def main() -> None:
    print("CLI Single-Agent Assistant started. Type 'exit', 'quit', or 'bye' to stop.\n")

    while True:
        try:
            user_question = input("User: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGood Bye 👋")
            break

        if not user_question:
            continue

        if user_question.lower() in {"exit", "bye", "quit"}:
            print("Good Bye 👋")
            break

        try:
            response = ask_agent(user_question)
            print(f"\nAI: {response.answer}")
            if response.tools_used:
                print(f"[Tools Used: {', '.join(response.tools_used)}]")
            if response.needs_clarification:
                print("[Note: Clarification needed]")
            print()
        except Exception as exc:
            print(f"\nError: {exc}\n")


if __name__ == "__main__":
    main()