import os

BOT_NAME = "corpusharvest"
SPIDER_MODULES = ["corpusharvest"]
USER_AGENT = "CorpusHarvest/0.1 (+https://github.com/virajpansuriya1703-bit/corpusharvest)"

# Be polite: follow robots.txt and slow down when a site slows down.
ROBOTSTXT_OBEY = True
AUTOTHROTTLE_ENABLED = True
DOWNLOAD_DELAY = 1
CONCURRENT_REQUESTS_PER_DOMAIN = 2
DEPTH_LIMIT = int(os.getenv("DEPTH_LIMIT", "3"))
CLOSESPIDER_PAGECOUNT = int(os.getenv("MAX_PAGES", "500"))

MIN_WORDS = int(os.getenv("MIN_WORDS", "50"))
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DATABASE = os.getenv("MONGO_DATABASE", "corpusharvest")
ITEM_PIPELINES = {
    "corpusharvest.pipelines.QualityPipeline": 100,
    "corpusharvest.pipelines.MongoPipeline": 200,
}

# Set REDIS_URL to share one crawl queue between several workers.
if redis_url := os.getenv("REDIS_URL"):
    REDIS_URL = redis_url
    SCHEDULER = "scrapy_redis.scheduler.Scheduler"
    DUPEFILTER_CLASS = "scrapy_redis.dupefilter.RFPDupeFilter"
    SCHEDULER_PERSIST = True
