"""Export self-contained offline HTML from the current local code."""
import argparse
from pathlib import Path
from presentation import render

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("evidence"))
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    for lang in ("en","es"):
        dest=a.out/f"rutasana-pitch-{lang}.html"
        dest.write_text(render(lang,offline=True),encoding="utf-8")
        print(dest)

if __name__=="__main__":
    main()
