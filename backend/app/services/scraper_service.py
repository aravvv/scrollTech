import asyncio
import aiohttp
import json
import feedparser
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from urllib.parse import urljoin, urlparse
import re
from newspaper import Article
import logging

class ScraperService:
    def __init__(self):
        self.session = None
        self.tech_sites = self._load_tech_sites()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def _load_tech_sites(self) -> List[Dict[str, str]]:
        """Load tech sites from configuration"""
        try:
            with open('../../../config/tech_sites.json', 'r') as f:
                data = json.load(f)
                return data['tech_sites']
        except Exception as e:
            logging.error(f"Could not load tech sites: {e}")
            return []
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(headers=self.headers)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def scrape_all_sites(self) -> List[Dict[str, Any]]:
        """Scrape all configured tech sites"""
        all_articles = []
        
        async with aiohttp.ClientSession(headers=self.headers) as session:
            tasks = []
            for site in self.tech_sites[:10]:  # Limit to first 10 sites for initial testing
                task = asyncio.create_task(self.scrape_site(session, site))
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, list):
                    all_articles.extend(result)
                elif isinstance(result, Exception):
                    logging.error(f"Scraping error: {result}")
        
        return all_articles
    
    async def scrape_site(self, session: aiohttp.ClientSession, site: Dict[str, str]) -> List[Dict[str, Any]]:
        """Scrape a single tech site"""
        site_name = site['name']
        site_url = site['url']
        
        logging.info(f"Scraping {site_name}...")
        
        try:
            # Try different scraping strategies based on the site
            if 'github.com' in site_url:
                return await self._scrape_github(session, site)
            elif 'reddit.com' in site_url:
                return await self._scrape_reddit(session, site)
            elif 'news.ycombinator.com' in site_url:
                return await self._scrape_hackernews(session, site)
            elif 'producthunt.com' in site_url:
                return await self._scrape_producthunt(session, site)
            else:
                # Generic RSS/HTML scraping
                return await self._scrape_generic(session, site)
                
        except Exception as e:
            logging.error(f"Error scraping {site_name}: {e}")
            return []
    
    async def _scrape_hackernews(self, session: aiohttp.ClientSession, site: Dict[str, str]) -> List[Dict[str, Any]]:
        """Scrape Hacker News front page"""
        try:
            async with session.get(site['url']) as response:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                articles = []
                stories = soup.find_all('tr', class_='athing')
                
                for story in stories[:20]:  # Get top 20 stories
                    try:
                        title_elem = story.find('span', class_='titleline').find('a')
                        title = title_elem.get_text().strip()
                        url = title_elem.get('href', '')
                        
                        # Make relative URLs absolute
                        if url.startswith('item?'):
                            url = f"https://news.ycombinator.com/{url}"
                        elif not url.startswith('http'):
                            continue
                        
                        # Get content by following the link
                        content = await self._extract_article_content(session, url)
                        
                        articles.append({
                            'title': title,
                            'url': url,
                            'content': content,
                            'source_name': site['name'],
                            'source_url': site['url'],
                            'published_date': datetime.utcnow(),
                            'category': 'Technology'
                        })
                        
                    except Exception as e:
                        logging.error(f"Error processing HN story: {e}")
                        continue
                
                return articles
                
        except Exception as e:
            logging.error(f"Error scraping Hacker News: {e}")
            return []
    
    async def _scrape_reddit(self, session: aiohttp.ClientSession, site: Dict[str, str]) -> List[Dict[str, Any]]:
        """Scrape Reddit subreddit"""
        try:
            # Add .json to get JSON response
            json_url = site['url'].rstrip('/') + '.json?limit=25'
            
            async with session.get(json_url) as response:
                data = await response.json()
                
                articles = []
                posts = data['data']['children']
                
                for post in posts:
                    post_data = post['data']
                    
                    # Skip pinned posts and ads
                    if post_data.get('stickied') or post_data.get('is_sponsored'):
                        continue
                    
                    title = post_data.get('title', '')
                    url = post_data.get('url', '')
                    selftext = post_data.get('selftext', '')
                    
                    # Use selftext if it's a text post, otherwise try to get content from URL
                    content = selftext if selftext else await self._extract_article_content(session, url)
                    
                    articles.append({
                        'title': title,
                        'url': url,
                        'content': content,
                        'source_name': site['name'],
                        'source_url': site['url'],
                        'published_date': datetime.fromtimestamp(post_data.get('created_utc', 0)),
                        'category': 'Technology'
                    })
                
                return articles
                
        except Exception as e:
            logging.error(f"Error scraping Reddit: {e}")
            return []
    
    async def _scrape_github(self, session: aiohttp.ClientSession, site: Dict[str, str]) -> List[Dict[str, Any]]:
        """Scrape GitHub trending"""
        try:
            async with session.get(site['url']) as response:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                articles = []
                repos = soup.find_all('article', class_='Box-row')
                
                for repo in repos[:15]:  # Get top 15 trending repos
                    try:
                        title_elem = repo.find('h2').find('a')
                        title = title_elem.get_text().strip()
                        repo_url = 'https://github.com' + title_elem.get('href')
                        
                        # Get description
                        desc_elem = repo.find('p', class_='col-9')
                        description = desc_elem.get_text().strip() if desc_elem else ""
                        
                        # Get language and stars info
                        meta_info = []
                        lang_elem = repo.find('span', {'itemprop': 'programmingLanguage'})
                        if lang_elem:
                            meta_info.append(f"Language: {lang_elem.get_text().strip()}")
                        
                        stars_elem = repo.find('a', {'href': lambda x: x and 'stargazers' in x})
                        if stars_elem:
                            meta_info.append(f"Stars: {stars_elem.get_text().strip()}")
                        
                        content = f"{description}\n\n{' | '.join(meta_info)}"
                        
                        articles.append({
                            'title': f"GitHub Trending: {title}",
                            'url': repo_url,
                            'content': content,
                            'source_name': site['name'],
                            'source_url': site['url'],
                            'published_date': datetime.utcnow(),
                            'category': 'Development'
                        })
                        
                    except Exception as e:
                        logging.error(f"Error processing GitHub repo: {e}")
                        continue
                
                return articles
                
        except Exception as e:
            logging.error(f"Error scraping GitHub: {e}")
            return []
    
    async def _scrape_producthunt(self, session: aiohttp.ClientSession, site: Dict[str, str]) -> List[Dict[str, Any]]:
        """Scrape Product Hunt (basic scraping since they have anti-bot measures)"""
        try:
            async with session.get(site['url']) as response:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # This is a basic implementation - Product Hunt has sophisticated anti-bot measures
                # In production, you'd want to use their API
                articles = []
                
                # Look for product cards (this selector might need adjustment)
                products = soup.find_all('div', class_=re.compile('.*product.*'))[:10]
                
                for i, product in enumerate(products):
                    try:
                        # Basic extraction - this is fragile and might need adjustment
                        title = f"Product Hunt Product #{i+1}"
                        content = "Product Hunt featured product"
                        
                        articles.append({
                            'title': title,
                            'url': site['url'],
                            'content': content,
                            'source_name': site['name'],
                            'source_url': site['url'],
                            'published_date': datetime.utcnow(),
                            'category': 'Products'
                        })
                        
                    except Exception as e:
                        continue
                
                return articles
                
        except Exception as e:
            logging.error(f"Error scraping Product Hunt: {e}")
            return []
    
    async def _scrape_generic(self, session: aiohttp.ClientSession, site: Dict[str, str]) -> List[Dict[str, Any]]:
        """Generic scraping using RSS feeds or HTML parsing"""
        articles = []
        
        # Try RSS first
        rss_articles = await self._try_rss_feed(session, site)
        if rss_articles:
            return rss_articles
        
        # Fall back to HTML scraping
        try:
            async with session.get(site['url']) as response:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # Look for common article patterns
                article_selectors = [
                    'article',
                    '.post',
                    '.article',
                    '.story',
                    '.entry',
                    'h2 a',
                    'h3 a'
                ]
                
                for selector in article_selectors:
                    elements = soup.select(selector)[:10]
                    
                    for elem in elements:
                        try:
                            if elem.name == 'a':
                                title = elem.get_text().strip()
                                url = urljoin(site['url'], elem.get('href', ''))
                            else:
                                link_elem = elem.find('a')
                                if not link_elem:
                                    continue
                                title = link_elem.get_text().strip()
                                url = urljoin(site['url'], link_elem.get('href', ''))
                            
                            if not title or not url:
                                continue
                            
                            # Get content
                            content = await self._extract_article_content(session, url)
                            
                            articles.append({
                                'title': title,
                                'url': url,
                                'content': content,
                                'source_name': site['name'],
                                'source_url': site['url'],
                                'published_date': datetime.utcnow(),
                                'category': 'Technology'
                            })
                            
                        except Exception as e:
                            continue
                    
                    if articles:  # If we found articles with this selector, stop trying others
                        break
                
                return articles[:10]  # Limit to 10 articles per site
                
        except Exception as e:
            logging.error(f"Error in generic scraping for {site['name']}: {e}")
            return []
    
    async def _try_rss_feed(self, session: aiohttp.ClientSession, site: Dict[str, str]) -> List[Dict[str, Any]]:
        """Try to find and parse RSS feed"""
        common_rss_paths = [
            '/feed',
            '/rss',
            '/feed.xml',
            '/rss.xml',
            '/atom.xml',
            '/feed/',
            '/feeds/all.atom.xml'
        ]
        
        for rss_path in common_rss_paths:
            try:
                rss_url = urljoin(site['url'], rss_path)
                
                async with session.get(rss_url) as response:
                    if response.status == 200:
                        rss_content = await response.text()
                        feed = feedparser.parse(rss_content)
                        
                        if feed.entries:
                            articles = []
                            
                            for entry in feed.entries[:15]:  # Limit to 15 articles
                                try:
                                    title = entry.get('title', '')
                                    url = entry.get('link', '')
                                    summary = entry.get('summary', entry.get('description', ''))
                                    
                                    # Parse published date
                                    published_date = datetime.utcnow()
                                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                                        try:
                                            published_date = datetime(*entry.published_parsed[:6])
                                        except:
                                            pass
                                    
                                    articles.append({
                                        'title': title,
                                        'url': url,
                                        'content': summary,
                                        'source_name': site['name'],
                                        'source_url': site['url'],
                                        'published_date': published_date,
                                        'category': 'Technology'
                                    })
                                    
                                except Exception as e:
                                    continue
                            
                            return articles
                            
            except Exception as e:
                continue
        
        return []
    
    async def _extract_article_content(self, session: aiohttp.ClientSession, url: str) -> str:
        """Extract article content using newspaper3k or basic scraping"""
        try:
            # Skip non-article URLs
            if not url or url.startswith('#') or 'javascript:' in url:
                return ""
            
            # Try newspaper3k first (but it might be slow)
            try:
                article = Article(url)
                article.download()
                article.parse()
                if article.text:
                    return article.text[:1500]  # Limit content length
            except:
                pass
            
            # Fallback to basic scraping
            async with session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Remove script and style elements
                    for script in soup(["script", "style"]):
                        script.decompose()
                    
                    # Try to find article content
                    content_selectors = [
                        'article',
                        '.content',
                        '.post-content',
                        '.entry-content',
                        '.article-body',
                        'main',
                        '.main-content'
                    ]
                    
                    for selector in content_selectors:
                        content_elem = soup.select_one(selector)
                        if content_elem:
                            text = content_elem.get_text().strip()
                            return text[:1500] if text else ""
                    
                    # Fallback to body text
                    body_text = soup.get_text()
                    return body_text[:1500] if body_text else ""
                    
        except Exception as e:
            logging.error(f"Error extracting content from {url}: {e}")
            return ""
        
        return ""
