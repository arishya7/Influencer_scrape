import pandas as pd
import re

def extract_children_info(bio):
    if pd.isna(bio):
        return {'num_children': None, 'children_ages': None}
    
    bio_str = str(bio)
    bio_lower = bio_str.lower()
    
    # Extended patterns for number of children (including Chinese characters)
    num_patterns = [
        r'(\d+)\s*(?:kids?|children|个娃|个宝|个孩子|娃)',
        r'(?:kids?|children|娃)[\s:]*(\d+)',
        r'(one|two|three|four|five|一个|两个|三个|四个|五个)\s*(?:kids?|children?|sons?|daughters?|boys?|girls?|babies?|toddlers?|infants?|newborns?|娃|宝宝|孩子)',
        r'(?:mother|mom|mum|mama|妈妈|麻麻|宝妈)\s*(?:of|to|有)\s*(\d+)',
        r'(?:father|dad|daddy|爸爸|奶爸)\s*(?:of|to|有)\s*(\d+)',
        r'(?:parent|家长)\s*(?:of|to|有)\s*(\d+)',
        r'(\d+)\s*(?:kids?|children|娃|宝)\s*(?:and|&|和)',
        r'raising\s*(\d+)',
        r'blessed\s*(?:mama|mom|mum|mother)\s*of\s*(\d+)',
        r'(?:mom|mum|mother|dad|father|parent|妈妈|爸爸)\s*(?:of|to|有)\s*(one|two|three|four|five|一|二|三|四|五)(?!\s*(?:year|岁))',
        r'(\d+)\s*(?:宝|娃|孩子)',
        r'(?:二胎|三胎|二娃|三娃)',  # Match terms like "second child", "three children"
        r'(?:大宝|二宝|三宝)',  # Match "eldest treasure", "second treasure", etc.
    ]
    
    # Extended emoji patterns (including Chinese-style emojis)
    baby_emoji_pattern = r'[👶🍼](?:\U0001F3FB|\U0001F3FC|\U0001F3FD|\U0001F3FE|\U0001F3FF)?'
    all_child_emoji_pattern = r'[👶🍼🧒👦👧🧑👸🤴👨👩](?:\U0001F3FB|\U0001F3FC|\U0001F3FD|\U0001F3FE|\U0001F3FF)?'
    emoji_matches = re.findall(all_child_emoji_pattern, bio_str)
    
    # Classify each emoji
    emoji_types = ['m' if re.match(baby_emoji_pattern, e) else 'y' for e in emoji_matches]

    # Family emoji clusters
    family_emojis = ['👨‍👩‍👧‍👦', '👩‍👩‍👦', '👨‍👨‍👦', '👩‍👧', '👨‍👦', '👩‍👦', '👨‍👩‍👦', '👨‍👩‍👧']
    family_emoji_count = sum(bio_str.count(e) for e in family_emojis)
    total_emoji_count = len(emoji_matches) + family_emoji_count

    # Extended age extraction patterns (including Chinese)
    age_patterns = [
        r'(\d+)\s*(?:year|yr|岁|y)s?\s*old',
        r'(\d+)\s*(?:month|mon|个月|m)s?\s*old',
        r'ages?\s*(\d+)\s*(?:y|yr|岁)?',
        r'(\d+)\s*(?:yo|y\.o\.|岁)',
        r'(\d+)(m)\b',
        r'(\d+)\s*(y|岁)\b',
        r'\b(\d{1,2})(?:yo|岁)\s*',
        r'ages?\s*(\d+)\s*(?:and|&|和)\s*(\d+)',
        r'#.*?(\d+)(?:yo|y\.o\.|year|岁)',
        r'\b(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:birth|bday|birthday|生日)\b',
        r'(\d{4})\s*(?:年|🐯|🐉|🐍|🐭|🐮)',  # Birth year patterns with zodiac
        r'(2\d{3})\s*[🐭🐮🐯🐰🐉🐍🐴🐑🐵🐔🐶🐷]',  # Year with zodiac emoji
    ]

    num_children = None
    ages = []
    age_numbers = []

    # Check for Chinese number words
    chinese_nums = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
        '两': 2, '俩': 2
    }
    
    # Check for "二胎", "三胎" patterns
    multi_child_pattern = r'([一二三四五六七八九十]?)(?:胎|娃|宝)'
    multi_child_matches = re.findall(multi_child_pattern, bio_str)
    if multi_child_matches:
        for match in multi_child_matches:
            if match in chinese_nums:
                if num_children is None or chinese_nums[match] > num_children:
                    num_children = chinese_nums[match]

    # Check for comma-separated ages
    comma_ages_pattern = r'\b(\d{1,2}(?:\s*[,，]\s*\d{1,2})+)\b'
    comma_ages_match = re.search(comma_ages_pattern, bio_str)
    
    if comma_ages_match:
        age_string = comma_ages_match.group(1)
        age_numbers = [a.strip() for a in re.split(r'[,，]', age_string)]
        if emoji_types and len(emoji_types) == len(age_numbers):
            ages = [f"{n}{emoji_types[i]}" for i, n in enumerate(age_numbers)]
        else:
            ages = [f"{n}y" for n in age_numbers]
        if num_children is None:
            num_children = len(ages)
    
    # Extract from patterns
    if not ages:
        for pattern in age_patterns:
            matches = re.findall(pattern, bio_lower)
            for match in matches:
                if isinstance(match, tuple):
                    if len(match) == 2 and match[1].isdigit():
                        age_numbers.extend([match[0], match[1]])
                    else:
                        num = match[0]
                        unit = match[1] if len(match) > 1 else ''
                        if unit in ['year', 'yr', 'yo', 'y.o.', 'y', '岁']:
                            ages.append(f"{num}y")
                        elif unit in ['month', 'mon', 'm', '个月']:
                            ages.append(f"{num}m")
                        else:
                            # Check if it's a birth year (4 digits starting with 20)
                            if num.isdigit() and len(num) == 4 and num.startswith('20'):
                                current_year = 2025  # Update this as needed
                                age = current_year - int(num)
                                if 0 < age < 18:  # Reasonable age range
                                    ages.append(f"{age}y")
                            else:
                                ages.append(f"{num}y")
                else:
                    ages.append(f"{match}y")
        
        # If only raw numbers found
        if age_numbers and not ages:
            if emoji_types and len(emoji_types) == len(age_numbers):
                ages = [f"{n}{emoji_types[i]}" for i, n in enumerate(age_numbers)]
            else:
                ages = [f"{n}y" for n in age_numbers]

    # If we found ages but no explicit number, infer count
    if num_children is None and ages:
        num_children = len(ages)

    # Try number patterns (including Chinese)
    if num_children is None:
        for pattern in num_patterns:
            match = re.search(pattern, bio_str)  # Use bio_str for Chinese characters
            if match:
                num_word = match.group(1)
                word_to_num = {
                    'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
                    'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
                    **chinese_nums
                }
                num_children = word_to_num.get(num_word, num_word)
                if isinstance(num_children, str) and num_children.isdigit():
                    num_children = int(num_children)
                break

    # Fallback: emoji count
    if num_children is None and total_emoji_count > 0:
        num_children = total_emoji_count

    # Detect twin/triplet mentions (including Chinese)
    twin_keywords = ['twin', 'twins', 'triplet', 'triplets', '双胞胎', '龙凤胎', '三胞胎']
    has_twins = any(word in bio_str for word in twin_keywords)

    # Deduplicate only if clearly one child or lack of emoji evidence
    if not has_twins and ((num_children in [None, 1]) or (total_emoji_count <= 1)):
        ages = list(dict.fromkeys(ages))

    # If one child but multiple distinct ages, keep one
    if (not has_twins) and (num_children == 1 or num_children is None) and len(ages) > 1:
        ages = ages[:1]

    return {
        'num_children': num_children,
        'children_ages': ', '.join(str(a) for a in ages) if ages else None
    }


def normalize_age(age_str):
    if pd.isna(age_str):
        return None
    
    result = []
    parts = re.split(r'[,，\s]+', str(age_str).replace("and", ",").replace("和", ","))
    
    for part in parts:
        part = part.strip().lower()
        if not part:
            continue
        
        num = re.findall(r'(\d+)', part)
        if not num:
            continue
        
        num = int(num[0])
        
        if 'm' in part or 'month' in part or 'mon' in part or '个月' in part:
            result.append(round(num / 12, 2))
        else:
            result.append(num)
    
    return ', '.join(str(r) for r in result) if result else None


def extract_contact_info(bio):
    if pd.isna(bio):
        return {'email': None, 'phone': None, "external_links": None}
    
    bio_str = str(bio)
    bio_lower = bio_str.lower()
    
    # Enhanced email pattern (including QQ emails with special formatting)
    email_patterns = [
        r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        r'\d+@qq\.com',
        r'\d+\s*[@©]\s*qq\.com',
        r'\d+\s*🌼\s*🐧🐧\.com',  # Special QQ email formatting
        r'\d+\s*🌀\s*qq\.com',
    ]
    
    email = None
    for pattern in email_patterns:
        email_match = re.search(pattern, bio_lower)
        if email_match:
            email = email_match.group(0)
            # Clean up special characters
            email = re.sub(r'[🌼🐧🌀©]', '@', email)
            email = re.sub(r'\s+', '', email)
            break
    
    # Enhanced phone pattern (Singapore, China, Malaysia formats)
    phone_patterns = [
        r'\b(?:\+65\s?)?[689]\d{7}\b',  # Singapore
        r'\b(?:\+86\s?)?1[3-9]\d{9}\b',  # China mobile
        r'\b(?:\+60\s?)?1[0-9]\d{7,8}\b',  # Malaysia
        r'\b\d{4}\s?\d{4}\b',  # Generic 8-digit
    ]
    
    phone = None
    for pattern in phone_patterns:
        phone_match = re.search(pattern, bio_str)
        if phone_match:
            phone = phone_match.group(0)
            break
    
    # Enhanced link pattern
    link_patterns = [
        r'https?://[^\s]+',
        r'www\.[^\s]+',
        r'[a-zA-Z]+://[^\s]+',
    ]
    
    links = []
    for pattern in link_patterns:
        links.extend(re.findall(pattern, bio_lower))
    external_links = ', '.join(set(links)) if links else None

    return {
        'email': email,
        'phone': phone,
        'external_links': external_links
    }


# Main execution
df = pd.read_excel('data/note_enriched.xlsx')

# Extract from bio
children_info_bio = df['bio'].apply(extract_children_info).apply(pd.Series)
contact_info_bio = df['bio'].apply(extract_contact_info).apply(pd.Series)

# # Extract from caption/tags
# children_info_caption = df['tags'].apply(extract_children_info).apply(pd.Series)
# contact_info_caption = df['tags'].apply(extract_contact_info).apply(pd.Series)

# Merge data: use bio data, fill None values with caption data
df['num_children'] = children_info_bio['num_children']
df['age_children'] = children_info_bio['children_ages']
df['age_children'] = df['age_children'].apply(normalize_age)
df['email'] = contact_info_bio['email']
df['phone'] = contact_info_bio['phone']
df['external_links'] = contact_info_bio['external_links']

df.to_excel('data/rednote_done.xlsx', index=False)

print("Processing complete! File saved to 'data/rednote_updated.xlsx'")