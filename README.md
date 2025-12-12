# Scrapify - Social Media Profile Scraper & Bio Parser

A Python-based toolkit for extracting and analyzing social media profile data. This includes scraping TikTok profiles using the Scrapfly API and parsing bio information from Instagram, TikTok, and RedNote to extract structured data about children, contact information, and more.

## Features

### TikTok Profile Scraper (main.py)
- Concurrent scraping of multiple TikTok profiles
- Extracts comprehensive profile information including:
  - User ID, username, and nickname
  - Bio and bio link
  - Verification status
  - Account privacy status
  - Follower, following, and like counts
  - Video count
  - Account creation date
  - Location
- Outputs data in clean JSON format
- Error handling and logging with Loguru

### Bio Parser for Instagram/TikTok (bio.py)
- Extracts structured data from user bios and captions:
  - **Children Information:**
    - Number of children (from text patterns like "mom of 3", emojis 👶, or family emojis)
    - Children's ages (supports formats like "5y", "8m", or comma-separated ages)
    - Handles twins/triplets mentions
  - **Contact Information:**
    - Email addresses
    - Phone numbers (Singapore format)
    - External links
    - Social media mentions (@username, #hashtag)
- Normalizes age data to standardized format
- Reads from Excel input and outputs enriched data

### RedNote Bio Parser (rednote.py)
- Similar bio parsing functionality with **Chinese language support**:
  - **Children Information:**
    - Detects Chinese patterns like "妈妈", "爸爸", "娃", "宝宝"
    - Recognizes Chinese numerals (一, 二, 三, etc.)
    - Handles patterns like "二胎", "三胎", "大宝", "二宝"
    - Supports Chinese age markers like "岁", "个月"
    - Birth year extraction with zodiac emojis (🐯, 🐉, 🐍, etc.)
  - **Contact Information:**
    - QQ email patterns (including special formatting like "123🌼🐧🐧.com")
    - Chinese phone numbers (+86 format)
    - Singapore and Malaysia phone formats
- Processes RedNote (Xiaohongshu/小红书) profile data

## Prerequisites

- Python 3.12 or higher
- Scrapfly API key (sign up at [scrapfly.io](https://scrapfly.io))
- A CSV file containing TikTok profile URLs

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd scrapify
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up your environment variables:
```bash
cp .env.example .env
```

5. Edit `.env` and add your Scrapfly API key:
```
SCRAPFLY_API_KEY=your_scrapfly_api_key_here
```

## Usage

### TikTok Profile Scraper

1. Prepare a CSV file with a column named `profile_url` containing TikTok profile URLs.

2. Update the CSV filename in [main.py](main.py):
```python
df = pd.read_csv("your_file.csv")
```

3. Run the scraper:
```bash
python main.py
```

4. The scraped data will be saved to a JSON file (e.g., `tiktok_profiles_9.json`).

### Bio Parser for Instagram/TikTok

1. Prepare an Excel file with columns `bio` and optionally `caption` containing user bio text.

2. Update the input filename in [bio.py](bio.py):
```python
df = pd.read_excel('data/tiktok_NEW_merged.xlsx')
```

3. Run the parser:
```bash
python bio.py
```

4. The enriched data will be saved to `data/tiktok_NEW_final.xlsx` with additional columns:
   - `num_children`: Number of children detected
   - `age_children`: Normalized ages in years (comma-separated)
   - `email`: Extracted email address
   - `phone`: Extracted phone number
   - `external_links`: Detected URLs
   - `mentions`: Social media mentions

### RedNote Bio Parser

1. Prepare an Excel file with a `bio` column containing RedNote user bios (Chinese/English).

2. Update the input filename in [rednote.py](rednote.py):
```python
df = pd.read_excel('data/note_enriched.xlsx')
```

3. Run the parser:
```bash
python rednote.py
```

4. The enriched data will be saved to `data/rednote_done.xlsx` with the same additional columns as the bio parser.

## Configuration

### TikTok Scraper Configuration

You can customize the scraper behavior by modifying these parameters in [main.py](main.py):

- **Country**: Change the `country` parameter in `ScrapeConfig` (default: "US")
- **URL range**: Adjust the list slicing in `df['profile_url'].dropna().tolist()[268:]`
- **Output filename**: Modify the `output_file` variable

### Bio Parser Configuration

Both [bio.py](bio.py) and [rednote.py](rednote.py) support customization:

- **Input/Output paths**: Modify the Excel file paths in the scripts
- **Extraction patterns**: Extend regex patterns in `extract_children_info()` and `extract_contact_info()` functions
- **Age normalization**: Adjust the `normalize_age()` function for different age format preferences

## Output Format

### TikTok Scraper Output

The scraper generates a JSON file with the following structure for each profile:

```json
{
  "id": "user_id",
  "secUid": "secure_user_id",
  "username": "unique_username",
  "nickname": "Display Name",
  "bio": "User bio text",
  "bio_link": "https://example.com",
  "verified": true,
  "is_private": false,
  "create_time": 1234567890,
  "location": "United States",
  "followers": 10000,
  "following": 500,
  "likes": 50000,
  "videos": 100,
  "profile_url": "https://www.tiktok.com/@username"
}
```

### Bio Parser Output

Both bio parsers add the following columns to your Excel file:

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `num_children` | Integer | Number of children detected | `2` |
| `age_children` | String | Normalized ages (comma-separated) | `5, 0.67` (5 years, 8 months) |
| `email` | String | Email address | `user@example.com` |
| `phone` | String | Phone number | `+65 91234567` |
| `external_links` | String | Comma-separated URLs | `https://example.com` |
| `mentions` | List/String | Social media handles | `['@username', '#hashtag']` |

#### Example Detection Patterns

**Children Information:**
- "mom of 3" → `num_children: 3`
- "5y, 8m" → `age_children: "5, 0.67"`
- "👶👶" → `num_children: 2`
- "妈妈有二宝" (Chinese) → `num_children: 2`
- "2020🐭" (birth year + zodiac) → `age_children: "5"` (calculated from current year)

**Contact Information:**
- "Contact: user@gmail.com" → `email: "user@gmail.com"`
- "123🌼🐧🐧.com" (QQ format) → `email: "123@qq.com"`
- "+65 91234567" → `phone: "+65 91234567"`


## Contributing

Feel free to open issues or submit pull requests for improvements.
