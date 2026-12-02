"""Helpers for build-pack.py: downloads and the output folder."""
import pathlib
import urllib.request

DIST = pathlib.Path(__file__).parent.parent / "dist"


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "tismcraft-skyfall/1.0"})
    return urllib.request.urlopen(request).read()
