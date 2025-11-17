# Reddit Web Scraper

A Python web scraper for extracting data from Reddit pages. This scraper collects titles, upvotes, comment counts, and time posted from Reddit posts. It also includes **sentiment analysis** and **popularity prediction** features.

## Features

- Scrape posts from any subreddit
- Scrape individual Reddit posts
- Extract: titles, upvotes, comment counts, time posted, author, subreddit, URLs
- **Sentiment Analysis**: Analyze the emotional tone of posts (positive, negative, neutral)
- **Popularity Prediction**: Predict potential popularity based on post features
- Save data to JSON files
- Support for different sort options (hot, new, top, rising)

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Scrape a Subreddit

```bash
python reddit_scraper.py <subreddit> [limit] [sort] [--no-sentiment] [--no-prediction]
```

**Examples:**
```bash
# Scrape 25 hot posts from r/python (with sentiment and prediction)
python reddit_scraper.py python

# Scrape 50 top posts from r/python
python reddit_scraper.py python 50 top

# Scrape 100 new posts from r/technology
python reddit_scraper.py technology 100 new

# Scrape without popularity prediction
python reddit_scraper.py python --no-prediction

# Scrape without sentiment analysis
python reddit_scraper.py python --no-sentiment
```

### Scrape a Specific Post

```bash
python reddit_scraper.py <post_url> [--no-sentiment] [--no-prediction]
```

**Example:**
```bash
python reddit_scraper.py https://www.reddit.com/r/python/comments/abc123/example_post/
```

## Parameters

- **subreddit**: Name of the subreddit (without r/)
- **limit**: Number of posts to retrieve (default: 25, max: 100)
- **sort**: Sort order - 'hot', 'new', 'top', or 'rising' (default: 'hot')
- **--no-sentiment**: Disable sentiment analysis
- **--no-prediction**: Disable popularity prediction

## Output

The scraper will:
1. Print all scraped posts to the console
2. Save data to a JSON file (`reddit_data.json` for subreddits, `reddit_post.json` for individual posts)

## Data Structure

Each post contains:
- `title`: Post title
- `upvotes`: Number of upvotes
- `comment_count`: Number of comments
- `time_posted`: Timestamp when the post was created
- `author`: Post author username
- `subreddit`: Subreddit name
- `url`: Link URL (if post contains a link)
- `permalink`: Reddit permalink to the post
- `sentiment`: Sentiment analysis results (if enabled)
  - `label`: Overall sentiment label (positive, negative, neutral)
  - `compound`: Compound sentiment score (-1 to 1)
  - `positive`: Positive sentiment score (0 to 1)
  - `neutral`: Neutral sentiment score (0 to 1)
  - `negative`: Negative sentiment score (0 to 1)
- `popularity_prediction`: Popularity prediction results (if enabled)
  - `score`: Predicted popularity score (0 to 100)
  - `category`: Popularity category (Very High, High, Medium, Low, Very Low)
  - `breakdown`: Feature contributions to the score
  - `features`: Extracted features used for prediction

## Sentiment Analysis

The scraper uses **VADER (Valence Aware Dictionary and sEntiment Reasoner)** for sentiment analysis, which is specifically designed for social media text. It analyzes both the post title and body text to determine:

- **Positive sentiment**: Posts with positive emotional tone
- **Negative sentiment**: Posts with negative emotional tone  
- **Neutral sentiment**: Posts with balanced or neutral tone

The sentiment analysis provides:
- A compound score ranging from -1 (most negative) to +1 (most positive)
- Individual scores for positive, neutral, and negative sentiment
- An overall label classification

## Popularity Prediction

The popularity predictor uses multiple features to estimate how popular a post might become:

### Features Used:
- **Sentiment**: Positive sentiment tends to correlate with higher engagement
- **Title Length**: Optimal length is 50-100 characters
- **Question Marks**: Questions often generate more comments
- **Exclamation Marks**: Can indicate excitement/engagement
- **All Caps Ratio**: Excessive caps are generally disliked
- **URL Presence**: Posts with external links often perform better
- **Time Factor**: Newer posts have more growth potential

### Prediction Output:
- **Score**: 0-100 scale indicating predicted popularity
- **Category**: Very High, High, Medium, Low, or Very Low
- **Breakdown**: Shows how each feature contributes to the score

## Using as a Module

You can also import and use the scraper in your own Python code:

```python
from reddit_scraper import RedditScraper, SentimentAnalyzer, PopularityPredictor

# Create scraper with sentiment and prediction enabled (default)
scraper = RedditScraper(enable_sentiment=True, enable_prediction=True)

# Or disable features if needed
scraper = RedditScraper(enable_sentiment=False, enable_prediction=False)

# Scrape a subreddit
posts = scraper.scrape_subreddit('python', limit=50, sort='top')

# Access sentiment and prediction data
for post in posts:
    if post.get('sentiment'):
        print(f"Sentiment: {post['sentiment']['label']}")
    if post.get('popularity_prediction'):
        print(f"Predicted Popularity: {post['popularity_prediction']['score']}/100")

# Use sentiment analyzer directly
analyzer = SentimentAnalyzer()
sentiment = analyzer.analyze("This is an amazing post!")
print(sentiment['label'])  # 'positive'

# Use popularity predictor directly
predictor = PopularityPredictor()
prediction = predictor.predict(post)
print(prediction['category'])  # 'High'
```

## Notes

- This scraper uses Reddit's JSON API endpoints, which are more reliable than HTML scraping
- Reddit may rate-limit requests if you make too many in a short time
- The scraper includes a User-Agent header to comply with Reddit's API usage guidelines
- **Sentiment Analysis**: Requires `vaderSentiment` package. If not installed, sentiment analysis will be disabled with a warning.
- **Popularity Prediction**: The prediction model uses heuristic-based features. For more accurate predictions, you could train a machine learning model using historical Reddit data.

