"""Unit tests for compare_dist.py: each regression an Astro upgrade could
introduce must be something the comparison reports.

    python -m pytest scripts/test_compare_dist.py -q

CI runs this in the import-check job of dependency-check.yml.
"""

import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import compare_dist as cd  # noqa: E402

PAGE = """<!doctype html><html lang="en"><head><meta charset="UTF-8">
<meta name="description" content="Minimal news"><title>World | NoFrills.news</title>
<link rel="stylesheet" href="/_assets/_slug_.BpkWZ3ps.css">
<script type="module" src="/_assets/hoisted.BgCNIpch.js"></script></head>
<body><main><div class="article-byline"><span>Dec 1, 2026</span> <span class="sep">&middot;</span> <span title="Old pipeline">via Example</span></div>
<p>Summary text.</p>
<nav class="pagination"><a href="/category/world/">1</a> <span class="current">2</span> <a href="/category/world/3">3</a></nav>
<a href="/article/שלום-עולם/">Hebrew</a></main></body></html>"""


def build(tmp_path, name, page, css="a{color:red}"):
    dist = tmp_path / name
    shutil.rmtree(dist, ignore_errors=True)
    (dist / "_assets").mkdir(parents=True)
    (dist / "index.html").write_text(page, encoding="utf-8")
    (dist / "_assets" / f"_slug_.{name[:6].ljust(6, 'x')}00.css").write_text(css, encoding="utf-8")
    return dist


def run(tmp_path, capsys, after, css_before="a{color:red}", css_after="a{color:red}", strict=False):
    a = build(tmp_path, "before", PAGE, css_before)
    b = build(tmp_path, "after", after, css_after)
    code = cd.compare(a, b, 0, strict, 12)
    return code, capsys.readouterr().out


def test_identical_builds_pass(tmp_path, capsys):
    code, out = run(tmp_path, capsys, PAGE, strict=True)
    assert code == 0
    assert "OK: builds are equivalent" in out


def test_whitespace_lost_between_inline_elements_fails(tmp_path, capsys):
    # What compressHTML: 'jsx' does to the byline and the pagination.
    after = PAGE.replace("</span> <span", "</span><span").replace("</a> <span", "</a><span")
    code, out = run(tmp_path, capsys, after)
    assert code == 1
    assert "visible text differs" in out


def test_whitespace_between_block_elements_is_not_text(tmp_path, capsys):
    after = PAGE.replace("</div>\n<p>", "</div><p>").replace(">\n<", "><")
    code, out = run(tmp_path, capsys, after, strict=True)
    assert code == 0, out


@pytest.mark.parametrize("old,new", [
    ('href="/category/world/3"', 'href="/3"'),
    ('href="/article/שלום-עולם/"', 'href="/article/%D7%A9%D7%9C%D7%95%D7%9D-%D7%A2%D7%95%D7%9C%D7%9D/"'),
    ('content="Minimal news"', 'content="Other"'),
    ('title="Old pipeline"', 'title="New pipeline"'),
    ('lang="en"', 'lang="de"'),
])
def test_reader_facing_attribute_change_fails(tmp_path, capsys, old, new):
    assert old in PAGE
    code, out = run(tmp_path, capsys, PAGE.replace(old, new))
    assert code == 1
    assert "links or labels differ" in out


def test_entity_spelling_is_not_a_difference(tmp_path, capsys):
    after = PAGE.replace("&middot;", "&#183;").replace('href="/category/world/3"', "href='/category/world/3'")
    code, out = run(tmp_path, capsys, after, strict=True)
    assert code == 0, out


def test_renamed_asset_is_reported_once_not_as_a_link_change(tmp_path, capsys):
    after = PAGE.replace("hoisted.BgCNIpch.js", "ClientRouter.astro_astro_type_script_index_0_lang.CtSceO8m.js")
    code, out = run(tmp_path, capsys, after)
    assert code == 0, out
    assert "links or labels differ" not in out
    code, out = run(tmp_path, capsys, after.replace('class="sep"', 'class="dot"'), strict=True)
    assert code == 1
    assert "other attribute values differ" in out


def test_doctype_case_is_markup_not_text(tmp_path, capsys):
    code, out = run(tmp_path, capsys, PAGE.replace("<!doctype html>", "<!DOCTYPE html>"))
    assert code == 0, out
    assert "visible text differs" not in out


def test_dropped_vendor_prefix_fails(tmp_path, capsys):
    before = ".t{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}"
    code, out = run(tmp_path, capsys, PAGE, css_before=before, css_after=".t{display:-webkit-box;-webkit-line-clamp:2}")
    assert code == 1
    assert "vendor-prefixed CSS removed: -webkit-box-orient" in out
    code, out = run(tmp_path, capsys, PAGE, css_before=before, css_after=before)
    assert code == 0, out


def test_changed_non_asset_file_fails(tmp_path, capsys):
    a = build(tmp_path, "before", PAGE)
    b = build(tmp_path, "after", PAGE)
    (a / "robots.txt").write_text("User-agent: *\n")
    (b / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    assert cd.compare(a, b, 0, False, 12) == 1
    assert "non-asset files differ" in capsys.readouterr().out
