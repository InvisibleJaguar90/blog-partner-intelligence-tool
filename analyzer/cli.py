import argparse


def parse_args():
    parser = argparse.ArgumentParser(
        prog="blog-analyzer",
        description="Analyze a blog or publisher site URL and generate a partner brief for Nestron.",
    )
    parser.add_argument(
        "url",
        help="URL of the blog or publisher site to analyze (e.g. https://www.example.com)",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        default=False,
        help="Write crawl_log.json with fetch diagnostics alongside other outputs.",
    )
    return parser.parse_args()
