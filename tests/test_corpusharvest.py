import mongomock
import pytest
from corpusharvest.pipelines import MongoPipeline, QualityPipeline
from corpusharvest.spider import CorpusSpider
from corpusharvest.text import extract, fingerprint
from scrapy.exceptions import DropItem
from scrapy.http import HtmlResponse

HTML = """<html><head><title> Sample  page </title></head><body>
<nav><p>Menu</p></nav>
<main><h1>Heading</h1><p>First <b>bold</b>\n text.</p>
<ul><li>One</li><li><p>Two</p></li></ul><script>var x = 1;</script>
<a href="/next">next</a> <a href="/skip" rel="nofollow">skip</a>
<a href="https://other.test/">other</a></main>
<footer><p>Copyright</p></footer></body></html>"""


def test_extract_keeps_content_and_drops_noise():
    assert extract(HTML) == ("Sample page", "Heading\nFirst bold text.\nOne\nTwo")


def test_extract_handles_empty_page():
    assert extract("") == ("", "")


def test_fingerprint_ignores_case_and_spacing():
    assert fingerprint("Hello  World") == fingerprint("hello world\n")
    assert fingerprint("hello") != fingerprint("world")


@pytest.mark.parametrize("host", ["https://site.test", "http://localhost:8000"])
def test_spider_yields_item_and_follows_allowed_links(host):
    spider = CorpusSpider(urls=f"{host}/")
    response = HtmlResponse(f"{host}/", body=HTML, encoding="utf-8")
    item, *requests = spider.parse(response)
    assert item["title"] == "Sample page"
    assert [r.url for r in requests] == [f"{host}/next"]


def test_spider_needs_a_url():
    with pytest.raises(ValueError):
        CorpusSpider()


def test_quality_pipeline():
    pipeline = QualityPipeline(min_words=5)
    assert pipeline.process_item({"words": 5, "url": "u"})
    with pytest.raises(DropItem):
        pipeline.process_item({"words": 4, "url": "u"})


def test_mongo_pipeline_stores_text_once():
    pipeline = MongoPipeline("mongodb://test", "db", mongomock.MongoClient)
    pipeline.open_spider()
    item = {"_id": "abc", "url": "https://site.test/a", "text": "hello"}
    pipeline.process_item(item)
    with pytest.raises(DropItem):
        pipeline.process_item(item | {"url": "https://site.test/b"})
    assert pipeline.documents.find_one({"_id": "abc"})["url"] == "https://site.test/a"
    pipeline.close_spider()
