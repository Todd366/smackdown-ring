import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "app.py"
OUTPUT = ROOT / "dist"
TARGETS = {"JOIN_HTML": "join.html", "RING_HTML": "index.html"}


def main() -> None:
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
    html_files = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        names = {target.id for target in node.targets if isinstance(target, ast.Name)}
        for name in names.intersection(TARGETS):
            html = ast.literal_eval(node.value)
            html = html.replace(
                "</head>",
                '  <script>window.RING_API_REQUIRED = true;</script>\n'
                '  <script src="/api/config.js"></script>\n</head>',
                1,
            )
            html_files[TARGETS[name]] = html

    if set(html_files) != set(TARGETS.values()):
        raise RuntimeError("Could not extract both web pages from app.py")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    for filename, html in html_files.items():
        (OUTPUT / filename).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
