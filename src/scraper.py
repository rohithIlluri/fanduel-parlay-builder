#!/usr/bin/env python3
"""
FanDuel Odds Scraper using Playwright.

This module provides browser automation to scrape live odds from FanDuel Sportsbook.
Requires playwright to be installed: pip install playwright && playwright install
"""

import json
import asyncio
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class ScrapedOdds:
    """Container for scraped odds data."""
    match: str
    league: str
    selection: str
    odds: int
    market: str
    scraped_at: str

    def to_dict(self) -> Dict:
        return asdict(self)


class FanDuelScraper:
    """
    Scraper for FanDuel Sportsbook odds.

    Uses Playwright for browser automation to handle dynamically rendered content.
    """

    BASE_URL = "https://sportsbook.fanduel.com"
    SOCCER_URL = f"{BASE_URL}/soccer"

    def __init__(self, headless: bool = True):
        """
        Initialize the scraper.

        Args:
            headless: Run browser in headless mode (default True)
        """
        self.headless = headless
        self.browser = None
        self.page = None
        self.results: List[ScrapedOdds] = []

    async def setup(self):
        """Initialize Playwright browser."""
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            raise ImportError(
                "Playwright not installed. Run: pip install playwright && playwright install"
            )

        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        self.page = await self.browser.new_page()

        # Set reasonable viewport
        await self.page.set_viewport_size({"width": 1280, "height": 800})

    async def teardown(self):
        """Clean up browser resources."""
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()

    async def navigate_to_soccer(self):
        """Navigate to FanDuel soccer section."""
        await self.page.goto(self.SOCCER_URL)
        await self.page.wait_for_load_state('networkidle')

    async def get_match_links(self, league: str = None) -> List[str]:
        """
        Get links to individual match pages.

        Args:
            league: Optional league filter (e.g., "Premier League")

        Returns:
            List of match page URLs
        """
        # Wait for match cards to load
        await self.page.wait_for_selector('[data-test-id="event-card"]', timeout=10000)

        # Get all match links
        links = await self.page.query_selector_all('a[href*="/soccer/"]')

        urls = []
        for link in links:
            href = await link.get_attribute('href')
            if href and '/event/' in href:
                full_url = f"{self.BASE_URL}{href}" if href.startswith('/') else href
                urls.append(full_url)

        return list(set(urls))  # Remove duplicates

    async def scrape_match_odds(self, match_url: str) -> List[ScrapedOdds]:
        """
        Scrape all available odds from a match page.

        Args:
            match_url: URL to the match page

        Returns:
            List of ScrapedOdds objects
        """
        await self.page.goto(match_url)
        await self.page.wait_for_load_state('networkidle')

        results = []
        timestamp = datetime.now().isoformat()

        # Get match title
        title_elem = await self.page.query_selector('h1')
        match_title = await title_elem.inner_text() if title_elem else "Unknown Match"

        # Try to extract league from breadcrumb or URL
        league = self._extract_league(match_url)

        # Scrape main market odds (moneyline)
        main_odds = await self._scrape_main_market()
        for odds in main_odds:
            results.append(ScrapedOdds(
                match=match_title,
                league=league,
                selection=odds['selection'],
                odds=odds['odds'],
                market='moneyline',
                scraped_at=timestamp
            ))

        # Try to click SGP tab and scrape additional markets
        sgp_odds = await self._scrape_sgp_markets()
        for odds in sgp_odds:
            results.append(ScrapedOdds(
                match=match_title,
                league=league,
                selection=odds['selection'],
                odds=odds['odds'],
                market=odds.get('market', 'sgp'),
                scraped_at=timestamp
            ))

        return results

    async def _scrape_main_market(self) -> List[Dict]:
        """Scrape main market (moneyline) odds."""
        results = []

        # Look for odds buttons
        buttons = await self.page.query_selector_all('[data-test-id="odds-button"]')

        for button in buttons:
            try:
                text = await button.inner_text()
                # Parse selection and odds from button text
                lines = text.strip().split('\n')
                if len(lines) >= 2:
                    selection = lines[0]
                    odds_str = lines[-1]
                    odds = self._parse_american_odds(odds_str)
                    if odds:
                        results.append({
                            'selection': selection,
                            'odds': odds
                        })
            except Exception:
                continue

        return results

    async def _scrape_sgp_markets(self) -> List[Dict]:
        """Scrape Same Game Parlay markets."""
        results = []

        # Try to click on SGP tab
        try:
            sgp_tab = await self.page.query_selector('text="Same Game Parlay"')
            if sgp_tab:
                await sgp_tab.click()
                await self.page.wait_for_load_state('networkidle')
        except Exception:
            return results

        # Scrape market categories
        categories = ['Goals', 'Corners', 'Shots on Target', 'Cards']

        for category in categories:
            try:
                # Click on category tab
                tab = await self.page.query_selector(f'text="{category}"')
                if tab:
                    await tab.click()
                    await asyncio.sleep(0.5)  # Wait for content

                    # Get odds from this category
                    buttons = await self.page.query_selector_all('[data-test-id="odds-button"]')

                    for button in buttons:
                        try:
                            text = await button.inner_text()
                            lines = text.strip().split('\n')
                            if len(lines) >= 2:
                                selection = lines[0]
                                odds_str = lines[-1]
                                odds = self._parse_american_odds(odds_str)
                                if odds:
                                    results.append({
                                        'selection': selection,
                                        'odds': odds,
                                        'market': category.lower().replace(' ', '_')
                                    })
                        except Exception:
                            continue
            except Exception:
                continue

        return results

    def _parse_american_odds(self, odds_str: str) -> Optional[int]:
        """Parse American odds from string."""
        try:
            # Remove any non-numeric characters except minus
            cleaned = ''.join(c for c in odds_str if c.isdigit() or c == '-')
            if cleaned:
                return int(cleaned)
        except ValueError:
            pass
        return None

    def _extract_league(self, url: str) -> str:
        """Extract league name from URL."""
        url_lower = url.lower()

        league_map = {
            'premier-league': 'Premier League',
            'la-liga': 'La Liga',
            'bundesliga': 'Bundesliga',
            'serie-a': 'Serie A',
            'ligue-1': 'Ligue 1',
            'champions-league': 'Champions League',
        }

        for key, value in league_map.items():
            if key in url_lower:
                return value

        return 'Unknown League'

    async def scrape_all_soccer(self) -> List[ScrapedOdds]:
        """
        Scrape odds from all available soccer matches.

        Returns:
            List of all scraped odds
        """
        await self.navigate_to_soccer()
        match_urls = await self.get_match_links()

        all_results = []

        for url in match_urls:
            try:
                results = await self.scrape_match_odds(url)
                all_results.extend(results)
                print(f"Scraped {len(results)} odds from {url}")
            except Exception as e:
                print(f"Error scraping {url}: {e}")
                continue

        self.results = all_results
        return all_results

    def save_results(self, filepath: str):
        """Save scraped results to JSON file."""
        data = [r.to_dict() for r in self.results]
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Saved {len(data)} odds to {filepath}")


async def main():
    """CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Scrape FanDuel soccer odds')
    parser.add_argument('--output', '-o', type=str, default='data/scraped-odds.json',
                        help='Output file path')
    parser.add_argument('--headless', action='store_true', default=True,
                        help='Run in headless mode')
    parser.add_argument('--visible', action='store_true',
                        help='Run with visible browser')

    args = parser.parse_args()

    headless = not args.visible

    scraper = FanDuelScraper(headless=headless)

    try:
        await scraper.setup()
        await scraper.scrape_all_soccer()
        scraper.save_results(args.output)
    finally:
        await scraper.teardown()


if __name__ == '__main__':
    asyncio.run(main())
