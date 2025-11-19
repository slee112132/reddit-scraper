# Reddit Web Scraper

A lightweight Python tool for scraping Reddit posts with optional **sentiment analysis** and **popularity prediction**. Supports scraping full subreddits or individual post URLs.

## Features
- Scrape posts from any subreddit
- Scrape individual Reddit posts
- Extract titles, upvotes, comments, timestamps, authors, URLs
- Optional sentiment analysis (VADER)
- Optional popularity prediction (heuristic-based)
- Save results to JSON
- Supports sorting: `hot`, `new`, `top`, `rising`

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Scrape a Subreddit
```bash
python reddit_scraper.py <subreddit> [limit] [sort] [--no-sentiment] [--no-prediction]
```
### Examples:
```bash
python reddit_scraper.py python
python reddit_scraper.py python 50 top
python reddit_scraper.py technology 100 new
python reddit_scraper.py python --no-prediction
```
### Scrape a Specific Post
```bash
python reddit_scraper.py <post_url>
```

## Using as a Module
```python
from reddit_scraper import RedditScraper

scraper = RedditScraper(enable_sentiment=True, enable_prediction=True)
posts = scraper.scrape_subreddit("python", limit=50)

for post in posts:
    print(post["title"], post.get("sentiment"), post.get("popularity_prediction"))
```

## Notes

- Uses Reddit’s JSON API endpoints

- Reddit may rate-limit requests

- Sentiment analysis requires vaderSentiment

- Popularity prediction is heuristic-based (not a trained ML model)
