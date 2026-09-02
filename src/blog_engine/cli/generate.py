"""
Command-line entry point: run the workflow and print a readable demo of
the writer/reviewer/reviser loop, without needing the browser/GUI.
"""
from blog_engine.graph.workflow import run_workflow


def run_demo(topic: str) -> None:
    """Small CLI version, useful if you want to demo without the browser."""
    result = run_workflow(topic)

    print("\n=== SELF-CORRECTING MULTI-AGENT DEMO ===")
    print(f"Provider: {result['provider']}")
    print(f"Model: {result['model']}")
    print(f"Topic: {topic}\n")

    for event in result["events"]:
        print(f"\n--- {event['agent'].upper()} ---")
        if event["agent"] == "reviewer":
            print("Decision:", event["decision"])
            print("Feedback:", event["feedback"] or "No changes needed")
        else:
            print(event["draft"])

    print("\n=== FINAL ANSWER ===")
    print(result["final_answer"])
    print(f"\nFinal decision: {result['final_decision']}")
    print(f"Revisions used: {result['revision_count']}")


def main() -> None:
    """Entry point registered as the `blog-engine` script in pyproject.toml."""
    topic = input("Enter a topic (example: What is an AI agent?): ").strip()
    if not topic:
        topic = "What is an AI agent?"
    run_demo(topic)


if __name__ == "__main__":
    main()
