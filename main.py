"""CLI entry point.

Usage:
    python main.py ingest data/sample_docs.txt
    python main.py ask "What is 15% of 2480?"
    python main.py chat
"""
from __future__ import annotations

import argparse
import logging
import sys

from src.engine import EngineResult, FunctionCallingEngine
from src.tools import ingest_text_file


def print_result(res: EngineResult, verbose: bool) -> None:
    if verbose:
        for t in res.tool_trace:
            status = "OK " if t.ok else "ERR"
            print(f"  [tool:{status}] {t.name}({t.arguments}) -> {str(t.result)[:150]}")
    print(f"\n{res.answer}\n")
    if verbose and not res.blocked:
        print(f"(rounds: {res.rounds}, tokens: {res.total_tokens})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="LLM function-calling engine")
    parser.add_argument("-v", "--verbose", action="store_true", help="show tool calls and token usage")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ingest = sub.add_parser("ingest", help="add a text file to the vector database")
    p_ingest.add_argument("path")

    p_ask = sub.add_parser("ask", help="ask one question")
    p_ask.add_argument("question")

    sub.add_parser("chat", help="interactive chat")

    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(message)s")

    if args.command == "ingest":
        n = ingest_text_file(args.path)
        print(f"Ingested {n} chunks from {args.path}")
        return 0

    engine = FunctionCallingEngine()
    if args.command == "ask":
        print_result(engine.run(args.question), args.verbose)
        return 0

    print("Type a question (or 'exit' to quit).")
    while True:
        try:
            q = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if q.lower() in {"exit", "quit"}:
            return 0
        if q:
            print_result(engine.run(q), args.verbose)


if __name__ == "__main__":
    sys.exit(main())
