from datetime import UTC, datetime
from urllib.parse import urlsplit

from scrapy import Spider
from scrapy.http import HtmlResponse
from scrapy.linkextractors import LinkExtractor

from .text import extract, fingerprint


class CorpusSpider(Spider):
    """Crawl the hosts of the start URLs: scrapy crawl corpus -a urls=https://example.com"""

    name = "corpus"

    def __init__(self, urls: str = "", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.start_urls = [u.strip() for u in urls.split(",") if u.strip()]
        if not self.start_urls:
            raise ValueError("pass at least one start URL with -a urls=...")
        self.allowed_domains = sorted({urlsplit(u).hostname for u in self.start_urls})
        self.links = LinkExtractor()

    def parse(self, response):
        if not isinstance(response, HtmlResponse):
            return
        title, text = extract(response.text)
        yield {
            "_id": fingerprint(text),
            "url": response.url,
            "title": title,
            "text": text,
            "words": len(text.split()),
            "fetched_at": datetime.now(UTC),
        }
        for link in self.links.extract_links(response):
            if not link.nofollow and urlsplit(link.url).hostname in self.allowed_domains:
                yield response.follow(link, callback=self.parse)
