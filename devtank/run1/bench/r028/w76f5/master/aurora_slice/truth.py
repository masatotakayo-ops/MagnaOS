"""Nothing invented on a signed-in page: the mockup's sample content is not painted (truth.css), and the
home widgets, toasts, and command list come from AURORA (truth.js). Applied after every other rewrite."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))

def page(html):
    with open(os.path.join(HERE, "truth.css"), "rb") as f:
        css = f.read()
    with open(os.path.join(HERE, "truth.js"), "rb") as f:
        script = f.read()
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    top, end, rest = (head + b"\n" + script + mark + tail).rpartition(b"</body>")
    if not mark or not end:
        raise RuntimeError("the page's closing marks were not found")
    return top + b"<style>" + css + b"</style>" + end + rest
