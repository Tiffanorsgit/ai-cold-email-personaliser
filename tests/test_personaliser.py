from personaliser.__main__ import variant
from personaliser.scrape import about_link, extract
from personaliser.stats import two_proportion_z
from personaliser.writer import valid

HTML = """<html><head><title>Kaapi Co | Filter coffee</title>
<meta name="description" content="Single-estate filter coffee from the Nilgiris, delivered across India."></head>
<body><nav><a href="/about-us">About</a></nav><h1>Coffee from our own estate</h1>
<p>We started in 2019 with one estate in Coonoor and now ship to 140 cities, with a new cold brew range this summer.</p>
<script>var x=1</script></body></html>"""


def test_extract_reads_useful_parts():
    info = extract(HTML)
    assert "Nilgiris" in info["description"]
    assert info["headings"] == ["Coffee from our own estate"]
    assert "cold brew" in info["paragraphs"][0]


def test_about_link_same_host():
    assert about_link(HTML, "https://kaapi.example") == "https://kaapi.example/about-us"


def test_line_rules():
    assert valid("Saw that Kaapi Co now ships Nilgiris filter coffee to 140 cities and just added a cold brew range.")
    assert not valid("Love what you are doing!")
    assert not valid("SKIP")


def test_variant_split_is_stable_and_balanced():
    emails = [f"user{i}@x.com" for i in range(1000)]
    a = sum(variant(e) == "A" for e in emails)
    assert 430 < a < 570
    assert variant("Same@X.com") == variant("same@x.com")


def test_z_test():
    z, p = two_proportion_z(40, 400, 15, 400)
    assert z > 3 and p < 0.01
    z, p = two_proportion_z(10, 100, 10, 100)
    assert p == 1.0
