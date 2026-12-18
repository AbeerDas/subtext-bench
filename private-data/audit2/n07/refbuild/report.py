"""Render an offline visual report from the reviewed aggregate file. No network or row data."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render(data):
    expected = {"openai", "anthropic", "sail", "ollama"}
    for task in ("pairs", "smoke", "contrast", "cei", "csc"):
        if set(data['tasks'][task]['direct']) != expected:
            raise ValueError("Report requires complete hosted runs")
    template = (HERE/'report-template.html').read_text()
    assert template.count('/*AGGREGATES*/') == 1
    return template.replace('/*AGGREGATES*/',json.dumps(data, allow_nan=False).replace('<','\\u003c'))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--data',type=Path,default=HERE/'results'/'pilot.json')
    args = cli.parse_args()
    html = render(json.loads(args.data.read_text()))
    args.destination.write_text(html,encoding='utf-8')
