from __future__ import annotations

import argparse
import json

from multi_agent_system import MultiAgentLegalSystem


def ascii_safe(text: object) -> str:
    value = str(text)
    replacements = {
        "\u2014": "-",
        "\u2013": "-",
        "\u2015": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
        "\xa0": " ",
    }
    for source, target in replacements.items():
        value = value.replace(source, target)
    return value.encode("ascii", "replace").decode("ascii")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the multi-agent legal research system.")
    parser.add_argument("--dataset", default="active")
    parser.add_argument("--query", required=True, help="Legal research question or compliance scenario.")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--use-llm", action="store_true", help="Enable slower Ollama-based agent synthesis instead of the fast deterministic agent path.")
    parser.add_argument("--json", action="store_true", help="Print the full supervisor packet as JSON.")
    parser.add_argument("--show-trace", action="store_true", help="Print the internal agent trace.")
    args = parser.parse_args()

    system = MultiAgentLegalSystem(dataset=args.dataset, use_llm=args.use_llm)
    packet = system.analyze(args.query, top_k=args.top_k)

    if args.json:
        print(json.dumps(packet.to_dict(), indent=2, ensure_ascii=False))
        return

    print("\n=== Executive Summary ===")
    print(ascii_safe(packet.executive_summary))
    print("\n=== Confidence And Compliance ===")
    print(f"Confidence Score: {packet.compliance.confidence_score * 100:.0f}% ({packet.compliance.confidence_label})")
    print(f"Risk Level: {packet.compliance.risk_level}")
    print(f"Compliance Summary: {ascii_safe(packet.compliance.summary)}")
    print("\n=== Final Answer ===")
    print(ascii_safe(packet.final_answer))
    if args.show_trace:
        print("\n=== Agent Trace ===")
        for item in packet.trace:
            print(ascii_safe(f"- {item.agent_name}: {item.action} -> {item.details}"))


if __name__ == "__main__":
    main()
