from pymongo import MongoClient
from scrapy.exceptions import DropItem


class QualityPipeline:
    """Drop pages that are too short to be useful."""

    def __init__(self, min_words: int):
        self.min_words = min_words

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getint("MIN_WORDS"))

    def process_item(self, item):
        if item["words"] < self.min_words:
            raise DropItem(f"only {item['words']} words: {item['url']}")
        return item


class MongoPipeline:
    """Store each distinct text once. The content hash is the document id."""

    def __init__(self, uri: str, database: str, client_factory=MongoClient):
        self.uri, self.database, self.client_factory = uri, database, client_factory

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings["MONGO_URI"], crawler.settings["MONGO_DATABASE"])

    def open_spider(self):
        self.client = self.client_factory(self.uri)
        self.documents = self.client[self.database]["documents"]

    def close_spider(self):
        self.client.close()

    def process_item(self, item):
        document = dict(item)
        result = self.documents.update_one(
            {"_id": document.pop("_id")}, {"$setOnInsert": document}, upsert=True
        )
        if result.upserted_id is None:
            raise DropItem(f"duplicate text: {item['url']}")
        return item
