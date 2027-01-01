"""Build and validate all dynamic SVGs before replacing the previous set."""
from pathlib import Path
from xml.etree import ElementTree

from activity import calendar_svg
from cards import panels
from metrics import fetch


def generate(data):
    files = {}
    for theme in ("light", "dark"):
        dark = theme == "dark"
        files[f"activity-{theme}.svg"] = calendar_svg(data["calendar"], dark)
        for mobile in [False, True]:
            name = "stats-mobile" if mobile else "stats"
            files[f"{name}-{theme}.svg"] = panels(data, dark, mobile)
    for value in files.values():
        root = ElementTree.fromstring(value)
        for anim in root.findall(".//*[@keyTimes]"):
            times = list(map(float, anim.get("keyTimes").split(";")))
            if not (times[0] == 0 and times[-1] == 1 and times == sorted(set(times))
                    and len(times) == len(anim.get("values").split(";"))):
                raise ValueError("Invalid animation timing")
    return files


def build(data):
    output = Path(__file__).resolve().parents[1] / "assets"
    for name, value in generate(data).items():
        (output / name).write_text(value.strip()+"\n", encoding="utf-8", newline="\n")
    print(f'{data["prs"]} PRs, {data["merged"]} merged, '
          f'{data["external"]} external repositories, '
          f'{data["calendar"]["totalContributions"]} calendar contributions')


if __name__ == "__main__":
    build(fetch())
