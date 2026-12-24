import posixpath
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = set()

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        url = urlsplit(dict(attrs).get("href") or "")
        if url.path and not url.scheme and not url.netloc:
            self.targets.add(posixpath.normpath(unquote(url.path).lstrip("/")))


class NavigationTests(unittest.TestCase):
    def test_landing_page_links_match_tracked_filenames(self):
        links = LocalLinks()
        links.feed((ROOT / "sujantech.html").read_text(encoding="utf-8"))
        links.close()

        # Git preserves filename case even on case-insensitive filesystems.
        files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        tracked = set(files.decode("utf-8").split("\0"))
        for target in sorted(links.targets):
            with self.subTest(target=target):
                self.assertIn(target, tracked)
        self.assertIn("freelancing.HTML", links.targets)
