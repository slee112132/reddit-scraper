"""
Reddit Web Scraper
Scrapes Reddit pages to extract titles, upvotes, comment counts, and time posted.
Includes sentiment analysis and popularity prediction.
"""

import requests
import json
from datetime import datetime, timezone
from typing import List, Dict, Optional
import sys

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    VADER_AVAILABLE = True
except ImportError:
    VADER_AVAILABLE = False
    print("Warning: vaderSentiment not installed. Sentiment analysis will be disabled.", file=sys.stderr)


class SentimentAnalyzer:
    """Analyzes sentiment of Reddit post titles and text."""
    
    def __init__(self):
        if VADER_AVAILABLE:
            self.analyzer = SentimentIntensityAnalyzer()
        else:
            self.analyzer = None
    
    def analyze(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment of text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with sentiment scores (compound, pos, neu, neg) and label
        """
        if not self.analyzer or not text:
            return {
                'compound': 0.0,
                'positive': 0.0,
                'neutral': 0.0,
                'negative': 0.0,
                'label': 'neutral'
            }
        
        scores = self.analyzer.polarity_scores(text)
        
        # Determine label based on compound score
        compound = scores['compound']
        if compound >= 0.05:
            label = 'positive'
        elif compound <= -0.05:
            label = 'negative'
        else:
            label = 'neutral'
        
        return {
            'compound': round(compound, 3),
            'positive': round(scores['pos'], 3),
            'neutral': round(scores['neu'], 3),
            'negative': round(scores['neg'], 3),
            'label': label
        }


class PopularityPredictor:
    """Predicts potential popularity of Reddit posts based on various features."""
    
    def __init__(self):
        # These weights are based on common patterns in Reddit popularity
        # Can be adjusted or trained with ML models
        self.weights = {
            'sentiment': 0.3,
            'title_length': 0.2,
            'question_mark': 0.1,
            'exclamation': 0.05,
            'all_caps_ratio': -0.1,  # Negative - all caps is often disliked
            'url_present': 0.15,
            'time_factor': 0.1
        }
    
    def predict(self, post: Dict, current_time: Optional[float] = None) -> Dict:
        """
        Predict popularity score for a post.
        
        Args:
            post: Post dictionary with title, sentiment, etc.
            current_time: Current Unix timestamp (defaults to now)
        
        Returns:
            Dictionary with popularity score and breakdown
        """
        if current_time is None:
            current_time = datetime.now(timezone.utc).timestamp()
        
        title = post.get('title', '')
        sentiment = post.get('sentiment', {})
        created_utc = post.get('created_utc', current_time)
        has_url = post.get('has_url', False)
        
        # Feature extraction
        features = self._extract_features(title, sentiment, created_utc, current_time, has_url)
        
        # Calculate weighted score
        score = 0.0
        breakdown = {}
        
        for feature, weight in self.weights.items():
            value = features.get(feature, 0)
            contribution = value * weight
            score += contribution
            breakdown[feature] = round(contribution, 3)
        
        # Normalize score to 0-100 range
        normalized_score = max(0, min(100, (score + 1) * 50))
        
        # Determine popularity category
        if normalized_score >= 70:
            category = 'Very High'
        elif normalized_score >= 55:
            category = 'High'
        elif normalized_score >= 45:
            category = 'Medium'
        elif normalized_score >= 30:
            category = 'Low'
        else:
            category = 'Very Low'
        
        return {
            'score': round(normalized_score, 2),
            'category': category,
            'breakdown': breakdown,
            'features': features
        }
    
    def _extract_features(self, title: str, sentiment: Dict, created_utc: float, current_time: float, has_url: bool = False) -> Dict:
        """Extract features from post for prediction."""
        features = {}
        
        # Sentiment feature (compound score normalized to -1 to 1)
        features['sentiment'] = sentiment.get('compound', 0.0)
        
        # Title length feature (normalized: optimal around 50-100 chars)
        title_len = len(title)
        if title_len == 0:
            features['title_length'] = 0
        elif 50 <= title_len <= 100:
            features['title_length'] = 1.0
        elif title_len < 50:
            features['title_length'] = title_len / 50
        else:
            # Penalize very long titles
            features['title_length'] = max(0, 1.0 - (title_len - 100) / 200)
        
        # Question mark feature (questions often get more engagement)
        features['question_mark'] = 1.0 if '?' in title else 0.0
        
        # Exclamation feature (moderate positive impact)
        features['exclamation'] = 1.0 if '!' in title else 0.0
        
        # All caps ratio (negative indicator)
        if title:
            caps_count = sum(1 for c in title if c.isupper() and c.isalpha())
            alpha_count = sum(1 for c in title if c.isalpha())
            features['all_caps_ratio'] = caps_count / alpha_count if alpha_count > 0 else 0
        else:
            features['all_caps_ratio'] = 0
        
        # URL presence
        features['url_present'] = 1.0 if has_url else 0.0
        
        # Time factor (newer posts have more potential, but this is relative)
        # For posts less than 24 hours old, give bonus
        age_hours = (current_time - created_utc) / 3600
        if age_hours < 1:
            features['time_factor'] = 1.0
        elif age_hours < 24:
            features['time_factor'] = 1.0 - (age_hours / 24) * 0.5
        else:
            features['time_factor'] = 0.5
        
        return features


class RedditScraper:
    """Scraper for Reddit pages using Reddit's JSON API."""
    
    def __init__(self, enable_sentiment: bool = True, enable_prediction: bool = True):
        self.base_url = "https://www.reddit.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.enable_sentiment = enable_sentiment and VADER_AVAILABLE
        self.enable_prediction = enable_prediction
        
        if self.enable_sentiment:
            self.sentiment_analyzer = SentimentAnalyzer()
        else:
            self.sentiment_analyzer = None
        
        if self.enable_prediction:
            self.popularity_predictor = PopularityPredictor()
        else:
            self.popularity_predictor = None
    
    def scrape_subreddit(self, subreddit: str, limit: int = 25, sort: str = 'hot') -> List[Dict]:
        """
        Scrape posts from a subreddit.
        
        Args:
            subreddit: Name of the subreddit (without r/)
            limit: Number of posts to retrieve (max 100)
            sort: Sort order ('hot', 'new', 'top', 'rising')
        
        Returns:
            List of dictionaries containing post data
        """
        url = f"{self.base_url}/r/{subreddit}/{sort}.json?limit={limit}"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            
            posts = []
            for child in data['data']['children']:
                post_data = child['data']
                posts.append(self._extract_post_data(post_data))
            
            return posts
        
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}", file=sys.stderr)
            return []
        except (KeyError, json.JSONDecodeError) as e:
            print(f"Error parsing data: {e}", file=sys.stderr)
            return []
    
    def scrape_post(self, post_url: str) -> Optional[Dict]:
        """
        Scrape a specific Reddit post.
        
        Args:
            post_url: Full URL to a Reddit post
        
        Returns:
            Dictionary containing post data, or None if error
        """
        # Ensure URL ends with .json
        if not post_url.endswith('.json'):
            post_url = post_url.rstrip('/') + '.json'
        
        try:
            response = requests.get(post_url, headers=self.headers)
            response.raise_for_status()
            data = response.json()
            
            # Reddit returns a list with post data and comments
            post_data = data[0]['data']['children'][0]['data']
            return self._extract_post_data(post_data)
        
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}", file=sys.stderr)
            return None
        except (KeyError, json.JSONDecodeError, IndexError) as e:
            print(f"Error parsing data: {e}", file=sys.stderr)
            return None
    
    def _extract_post_data(self, post_data: Dict) -> Dict:
        """
        Extract relevant data from a Reddit post.
        
        Args:
            post_data: Raw post data from Reddit API
        
        Returns:
            Dictionary with extracted post information
        """
        # Convert Unix timestamp to readable datetime
        created_utc = post_data.get('created_utc', 0)
        time_posted = datetime.fromtimestamp(created_utc).strftime('%Y-%m-%d %H:%M:%S UTC')
        
        title = post_data.get('title', 'N/A')
        selftext = post_data.get('selftext', '')
        
        # Combine title and selftext for sentiment analysis
        text_for_sentiment = title
        if selftext and len(selftext) > 0:
            text_for_sentiment += ' ' + selftext[:500]  # Limit text length
        
        result = {
            'title': title,
            'upvotes': post_data.get('ups', 0),
            'comment_count': post_data.get('num_comments', 0),
            'time_posted': time_posted,
            'created_utc': created_utc,
            'author': post_data.get('author', 'N/A'),
            'subreddit': post_data.get('subreddit', 'N/A'),
            'url': post_data.get('url', 'N/A'),
            'permalink': f"{self.base_url}{post_data.get('permalink', '')}",
            'has_url': post_data.get('url', '') not in ['', 'N/A'] and not post_data.get('is_self', True)
        }
        
        # Add sentiment analysis
        if self.enable_sentiment and self.sentiment_analyzer:
            result['sentiment'] = self.sentiment_analyzer.analyze(text_for_sentiment)
        else:
            result['sentiment'] = None
        
        # Add popularity prediction
        if self.enable_prediction and self.popularity_predictor:
            # Update url_present feature if we have sentiment
            if result['sentiment']:
                result['popularity_prediction'] = self.popularity_predictor.predict(result)
            else:
                # Create a minimal sentiment dict for prediction
                temp_post = result.copy()
                temp_post['sentiment'] = {'compound': 0.0}
                result['popularity_prediction'] = self.popularity_predictor.predict(temp_post)
        else:
            result['popularity_prediction'] = None
        
        return result
    
    def save_to_json(self, posts: List[Dict], filename: str = 'reddit_data.json'):
        """Save scraped data to a JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(posts, f, indent=2, ensure_ascii=False)
        print(f"Data saved to {filename}")
    
    def print_posts(self, posts: List[Dict]):
        """Print posts in a readable format."""
        for i, post in enumerate(posts, 1):
            print(f"\n{'='*80}")
            print(f"Post #{i}")
            print(f"{'='*80}")
            print(f"Title: {post['title']}")
            print(f"Upvotes: {post['upvotes']}")
            print(f"Comments: {post['comment_count']}")
            print(f"Time Posted: {post['time_posted']}")
            print(f"Author: {post['author']}")
            print(f"Subreddit: r/{post['subreddit']}")
            print(f"URL: {post['url']}")
            print(f"Permalink: {post['permalink']}")
            
            # Print sentiment analysis
            if post.get('sentiment'):
                sentiment = post['sentiment']
                print(f"\nSentiment Analysis:")
                print(f"  Label: {sentiment['label'].upper()}")
                print(f"  Compound Score: {sentiment['compound']:.3f} (range: -1 to 1)")
                print(f"  Positive: {sentiment['positive']:.3f} | Neutral: {sentiment['neutral']:.3f} | Negative: {sentiment['negative']:.3f}")
            
            # Print popularity prediction
            if post.get('popularity_prediction'):
                pred = post['popularity_prediction']
                print(f"\nPopularity Prediction:")
                print(f"  Score: {pred['score']:.2f}/100 ({pred['category']})")
                if pred.get('breakdown'):
                    print(f"  Feature Contributions:")
                    for feature, value in pred['breakdown'].items():
                        print(f"    - {feature}: {value:+.3f}")


def main():
    """Main function to run the scraper."""
    # Check for flags
    enable_sentiment = '--no-sentiment' not in sys.argv
    enable_prediction = '--no-prediction' not in sys.argv
    
    # Remove flags from argv for argument parsing
    sys.argv = [arg for arg in sys.argv if not arg.startswith('--')]
    
    scraper = RedditScraper(enable_sentiment=enable_sentiment, enable_prediction=enable_prediction)
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python reddit_scraper.py <subreddit> [limit] [sort] [--no-sentiment] [--no-prediction]")
        print("  python reddit_scraper.py <post_url> [--no-sentiment] [--no-prediction]")
        print("\nExamples:")
        print("  python reddit_scraper.py python")
        print("  python reddit_scraper.py python 50 top")
        print("  python reddit_scraper.py https://www.reddit.com/r/python/comments/...")
        print("  python reddit_scraper.py python --no-prediction  # Disable popularity prediction")
        sys.exit(1)
    
    input_arg = sys.argv[1]
    
    # Check if it's a URL
    if input_arg.startswith('http'):
        post = scraper.scrape_post(input_arg)
        if post:
            scraper.print_posts([post])
            scraper.save_to_json([post], 'reddit_post.json')
    else:
        # It's a subreddit name
        subreddit = input_arg
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 25
        sort = sys.argv[3] if len(sys.argv) > 3 else 'hot'
        
        print(f"Scraping r/{subreddit} ({sort}, limit: {limit})...")
        posts = scraper.scrape_subreddit(subreddit, limit=limit, sort=sort)
        
        if posts:
            scraper.print_posts(posts)
            scraper.save_to_json(posts)
            print(f"\n\nTotal posts scraped: {len(posts)}")
        else:
            print("No posts found or error occurred.")


if __name__ == '__main__':
    main()