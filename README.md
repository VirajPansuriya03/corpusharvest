# CorpusHarvest

A polite web crawler that turns websites into clean, deduplicated text, stored in MongoDB. Built with Scrapy and BeautifulSoup.

Status: first version, written in January 2027.

- Removes menus, footers, scripts and forms, and keeps the main content
- Skips pages with too little text
- Stores each distinct text once, using a content hash as the document id
- Follows `robots.txt`, respects `nofollow` and throttles itself
- Can share one crawl queue between workers through Redis (optional)

## Run

Needs Python 3.11+ and MongoDB.

```bash
git clone https://github.com/virajpansuriya1703-bit/corpusharvest.git
cd corpusharvest
pip install -e ".[dev]"
docker run -d -p 127.0.0.1:27017:27017 mongo:8

scrapy crawl corpus -a urls=https://quotes.toscrape.com
```

Separate several start URLs with commas. The crawler stays on the hosts you give it.

## Configuration

| Variable | Default | Meaning |
| --- | --- | --- |
| `MONGO_URI` | `mongodb://localhost:27017` | MongoDB server |
| `MONGO_DATABASE` | `corpusharvest` | Database name |
| `MIN_WORDS` | `50` | Shortest page to keep |
| `DEPTH_LIMIT` | `3` | How many links deep to go |
| `MAX_PAGES` | `500` | Stop after this many pages |
| `REDIS_URL` | not set | Shared queue for several workers |

For several workers, install `pip install -e ".[distributed]"`, set `REDIS_URL` and start the same command on each machine.

## Limits

- Pages that need JavaScript to show their text are not rendered.
- Deduplication finds identical text, not near-duplicates.
- Check a site's terms and the licence of its content before you crawl it.

## Test

```bash
pytest
```

## License

MIT
