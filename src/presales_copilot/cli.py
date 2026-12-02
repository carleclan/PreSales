"""Command line interface.

    presales-copilot deals
    presales-copilot show hartwell-freight
    presales-copilot analyse hartwell-freight 2026-11-18-discovery.md [--save] [--json]
    presales-copilot analyse-file path/to/transcript.md [--context brief.md]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .analyzer import AnalysisError, analyse_call
from .deals import DealNotFound, DealStore
from .render import analysis_markdown, deal_markdown


def _cmd_deals(store: DealStore, _: argparse.Namespace) -> int:
    ids = store.list_ids()
    if not ids:
        print(f"No deals found in {store.root}")
        return 1
    for deal_id in ids:
        deal = store.load(deal_id)
        print(f"{deal_id:24} {deal.account}: {deal.opportunity} [{deal.stage}]")
    return 0


def _cmd_show(store: DealStore, args: argparse.Namespace) -> int:
    print(deal_markdown(store.load(args.deal_id)))
    calls = store.list_calls(args.deal_id)
    if calls:
        print("Transcripts available: " + ", ".join(calls))
    return 0


def _emit(analysis, as_json: bool, title: str) -> None:
    print(analysis.model_dump_json(indent=2) if as_json else analysis_markdown(analysis, title))


def _cmd_analyse(store: DealStore, args: argparse.Namespace) -> int:
    transcript = store.read_call(args.deal_id, args.call)
    analysis = analyse_call(transcript, store.brief(args.deal_id))
    _emit(analysis, args.json, f"{store.load(args.deal_id).account}: {args.call}")
    if args.save:
        store.record_analysis(args.deal_id, args.call, analysis)
        print(f"\nSaved analysis and updated deal scorecard for {args.deal_id}.", file=sys.stderr)
    return 0


def _cmd_analyse_file(_: DealStore, args: argparse.Namespace) -> int:
    transcript = Path(args.path).read_text()
    context = Path(args.context).read_text() if args.context else ""
    _emit(analyse_call(transcript, context), args.json, Path(args.path).name)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="presales-copilot", description=__doc__.split("\n")[0])
    p.add_argument("--deals-dir", help="Folder of deals (default: ./deals or $PRESALES_DEALS_DIR)")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("deals", help="List deals").set_defaults(func=_cmd_deals)

    s = sub.add_parser("show", help="Show a deal and its MEDDPICC scorecard")
    s.add_argument("deal_id")
    s.set_defaults(func=_cmd_show)

    a = sub.add_parser("analyse", help="Analyse a transcript stored with a deal")
    a.add_argument("deal_id")
    a.add_argument("call", help="Transcript file name in deals/<id>/calls/")
    a.add_argument("--save", action="store_true", help="Save the analysis and update the deal scorecard")
    a.add_argument("--json", action="store_true", help="Output raw JSON")
    a.set_defaults(func=_cmd_analyse)

    f = sub.add_parser("analyse-file", help="Analyse any transcript file")
    f.add_argument("path")
    f.add_argument("--context", help="Optional account brief file")
    f.add_argument("--json", action="store_true")
    f.set_defaults(func=_cmd_analyse_file)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = DealStore(args.deals_dir)
    try:
        return args.func(store, args)
    except (DealNotFound, FileNotFoundError, AnalysisError) as exc:
        msg = f"Deal not found: {exc}" if isinstance(exc, DealNotFound) else str(exc)
        print(f"Error: {msg}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
