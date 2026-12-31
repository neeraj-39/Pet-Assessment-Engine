"""Build the 25 sample scorecards for ferrets, gerbils, rats, mice and chinchillas.

  python3 tools/make_samples.py           HTML files in output/<animal>/samples/, one for a computer and one for a phone
  python3 tools/make_samples.py --pdf     also prints each one to PDF with Chrome or Edge, if one is installed
  python3 tools/make_samples.py ferret    only that animal
"""
import importlib, json, os, shutil, subprocess, sys

SAMPLES = {
    "ferret": [("bandit", "healthy adult"), ("noodle", "young no vaccines"), ("maple", "overweight senior"), ("willow", "pregnant"), ("ziggy", "Emergency stop")],
    "gerbil": [("pippin", "healthy adult"), ("tumble", "young first seizure"), ("clementine", "overweight senior"), ("hazelnut", "pregnant"), ("dash", "Emergency stop")],
    "rat": [("remy", "healthy adult"), ("pixel", "young sneezing"), ("ginger", "overweight senior"), ("olive", "pregnant"), ("biscuit", "Emergency stop")],
    "mouse": [("poppy", "healthy adult"), ("jasper", "young fighting"), ("truffle", "overweight senior"), ("clover", "pregnant"), ("pepper", "Emergency stop")],
    "chinchilla": [("pebble", "healthy adult"), ("smokey", "young male"), ("duchess", "overweight senior"), ("luna", "pregnant"), ("storm", "Emergency stop")]}
BROWSERS = ["google-chrome", "chromium", "chrome", "msedge", r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)   # so "import engine" works from any folder
from engine import render  # noqa: E402


def main(args):
    pdf, animals = "--pdf" in args, [a for a in args if not a.startswith("--")] or list(SAMPLES)
    browser = next((b for b in (shutil.which(x) or (x if os.path.exists(x) else None) for x in BROWSERS) if b), None) if pdf else None
    if pdf and not browser:
        print("Chrome or Edge wasn't found, so only HTML files are made. Open one and print it to PDF.")
    for animal in animals:
        if animal not in SAMPLES:
            raise SystemExit(f"Unknown animal {animal!r}. Choose from: {', '.join(SAMPLES)}.")
        report = importlib.import_module(f"engine.{animal}.report")
        folder = os.path.join(ROOT, "output", animal, "samples")
        os.makedirs(folder, exist_ok=True)
        for i, (name, what) in enumerate(SAMPLES[animal], 1):
            with open(os.path.join(ROOT, "examples", animal, f"{name}-answers.json"), encoding="utf-8") as f:
                result = report.build(json.load(f))
            title = f"{animal.capitalize()} Sample {i} " + (what if result["aborted"] else f"{name.capitalize()} {what}")
            path = os.path.join(folder, title + ".html")
            for file, view in ((path, "web"), (path[:-5] + " mobile.html", "mobile")):
                with open(file, "w", encoding="utf-8") as f:
                    f.write(render.render(result["content"], view))
            print(f"{title}: " + ("emergency stop, no score" if result["aborted"] else f"{result['scores']['overall']}/100 ({result['scores']['band']})"))
            if browser:
                subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer"] + (["--no-sandbox"] if sys.platform == "linux" else []) + [f"--print-to-pdf={path[:-5]}.pdf", "file:///" + path.replace(os.sep, "/").lstrip("/")],
                               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print("Saved in output/<animal>/samples/")


if __name__ == "__main__":
    main(sys.argv[1:])
