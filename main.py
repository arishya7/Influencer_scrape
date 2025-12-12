import asyncio
import json
import os
from typing import Dict, List
from loguru import logger as log
from scrapfly import ScrapeConfig, ScrapflyClient, ScrapeApiResponse
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

SCRAPFLY = ScrapflyClient(key=os.getenv("SCRAPFLY_API_KEY"))

def parse_profile(response: ScrapeApiResponse):
    """parse profile data from hidden scripts on the HTML"""
    selector = response.selector
    data = selector.xpath("//script[@id='__UNIVERSAL_DATA_FOR_REHYDRATION__']/text()").get()
    
    if not data:
        log.warning("Could not find __UNIVERSAL_DATA_FOR_REHYDRATION__ script")
        return None
    
    try:
        profile_data = json.loads(data)["__DEFAULT_SCOPE__"]["webapp.user-detail"]["userInfo"]
        return profile_data
    except (KeyError, json.JSONDecodeError) as e:
        log.error(f"Error parsing profile data: {e}")
        return None


async def scrape_profiles(urls: List[str]) -> List[Dict]:
    """scrape tiktok profiles data from their URLs"""
    to_scrape = [ScrapeConfig(url, country="US") for url in urls]
    data = []
    
    # scrape the URLs concurrently
    async for response in SCRAPFLY.concurrent_scrape(to_scrape):
        profile_data = parse_profile(response)
        if profile_data:
            data.append(profile_data)
    
    log.success(f"scraped {len(data)} profiles from profile pages")
    return data


def format_profile(profile_data: Dict) -> Dict:
    """format profile data into a clean structure (extended)"""
    if not profile_data:
        return None

    user = profile_data.get('user', {})
    stats = profile_data.get('stats', {})
    aweme_user = profile_data.get('userInfo') or profile_data.get('user') or {}

    return {
        'id': user.get('id') or aweme_user.get('id'),
        'secUid': user.get('secUid') or aweme_user.get('secUid'),
        'username': user.get('uniqueId') or aweme_user.get('uniqueId'),
        'nickname': user.get('nickname') or aweme_user.get('displayName'),
        'bio': user.get('signature') or aweme_user.get('signature'),
        'bio_link': (user.get('bioLink') or {}).get('link') if isinstance(user.get('bioLink'), dict) else user.get('bioLink'),
        'verified': bool(user.get('verified') or aweme_user.get('verified')),
        'is_private': bool(user.get('isPrivate') or user.get('is_secret') or aweme_user.get('isPrivate')),
        'create_time': user.get('createTime') or aweme_user.get('createTime'),
        'location': user.get('location') or aweme_user.get('location'),
        'followers': int(stats.get('followerCount') or stats.get('follower_count') or 0),
        'following': int(stats.get('followingCount') or 0),
        'likes': int(stats.get('heartCount') or stats.get('diggCount') or 0),
        'videos': int(stats.get('videoCount') or 0),
        'profile_url': f"https://www.tiktok.com/@{user.get('uniqueId') or aweme_user.get('uniqueId')}"
    }



async def main():
    """Example usage"""
    df = pd.read_csv("tiktok_allnew.csv")
    urls = df['profile_url'].dropna().tolist()[268:] 
    log.info(f"Starting to scrape {len(urls)} profiles...")
    
    # Scrape profiles
    profiles = await scrape_profiles(urls)
    
    # Format results
    formatted_profiles = [format_profile(p) for p in profiles if p]

    # Save to JSON
    output_file = "tiktok_profiles_9.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(formatted_profiles, f, indent=2, ensure_ascii=False)

    log.success(f"Saved {len(formatted_profiles)} profiles to {output_file}")


if __name__ == "__main__":
    asyncio.run(main())

