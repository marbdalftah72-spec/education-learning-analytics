"""Command-line interface: demo, stats, report, seed, and analyze."""
from __future__ import annotations
import argparse, json, sys
from .api import LearningAnalyticsAPI
from .errors import AnalyticsError

def build_parser():
    parser=argparse.ArgumentParser(prog="education-analytics",
        description="Education Learning Analytics command line")
    sub=parser.add_subparsers(dest="command", required=True)
    demo=sub.add_parser("demo",help="print a Markdown report from demo data")
    demo.add_argument("--format",choices=["markdown","json"],default="markdown")
    sub.add_parser("stats",help="print demo platform counts as JSON")
    report=sub.add_parser("report",help="report for one learner in demo data")
    report.add_argument("learner_id")
    report.add_argument("--format",choices=["markdown","json"],default="markdown")
    seed=sub.add_parser("seed",help="write demo data to a JSON file")
    seed.add_argument("output")
    analyze=sub.add_parser("analyze",help="analyze a saved JSON data file")
    analyze.add_argument("input")
    analyze.add_argument("--format",choices=["markdown","json"],default="markdown")
    top=sub.add_parser("top",help="show top learners in demo data")
    top.add_argument("--limit",type=int,default=5)
    return parser

def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        if args.command=="seed":
            api=LearningAnalyticsAPI.demo(); print(api.save(args.output)); return 0
        if args.command=="analyze":
            api=LearningAnalyticsAPI.from_file(args.input)
            print(json.dumps(api.platform_dashboard(),indent=2)
                  if args.format=="json" else api.platform_markdown(),end="")
            return 0
        api=LearningAnalyticsAPI.demo()
        if args.command=="demo":
            print(json.dumps(api.platform_dashboard(),indent=2)
                  if args.format=="json" else api.platform_markdown(),end="")
        elif args.command=="stats":
            print(json.dumps(api.counts(),indent=2,sort_keys=True))
        elif args.command=="report":
            print(json.dumps(api.learner_dashboard(args.learner_id),indent=2)
                  if args.format=="json" else api.learner_markdown(args.learner_id),end="")
        elif args.command=="top":
            for row in api.top_learners(args.limit):
                print(f"{row['learner_id']} {row['name']}: {row['average']}%")
        return 0
    except AnalyticsError as exc:
        print(f"error: {exc}",file=sys.stderr); return 2

if __name__=="__main__":
    raise SystemExit(main())
