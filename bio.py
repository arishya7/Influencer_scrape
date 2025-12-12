import pandas as pd
import re

import re
import pandas as pd

def extract_children_info(bio):
    if pd.isna(bio):
        return {'num_children': None, 'children_ages': None}
    
    bio_str = str(bio)
    bio_lower = bio_str.lower()
    
    # Patterns for number of children
    num_patterns = [
        r'(\d+)\s+(?:kids?|children)',
        r'(?:kids?|children)[\s:]+(\d+)',
        r'(one|two|three|four|five)\s+(?:kids?|children?|sons?|daughters?|boys?|girls?|babies?|toddlers?|infants?|newborns?|girl?|boy)',
        r'mother of (\d+)',
        r'mom of (\d+)',
        r'father of (\d+)',
        r'dad of (\d+)',
        r'parent of (\d+)',
        r'mum to (\d+)',
        r'mom to (\d+)',
        r'(?:proud\s+)?(?:mama|mom|mum|mother|dad|father)\s+(?:of|to)\s+(\d+)',  
        r'(\d+)\s*(?:kids?|children)\s+(?:and|&)', 
        r'raising\s+(\d+)', 
        r'blessed\s+(?:mama|mom|mum)\s+of\s+(\d+)',
        r'(?:mom|mum|mother|dad|father|parent)\s+of\s+(one|two|three|four|five|six|seven|eight|nine|ten)(?!\s+(?:kids?|children|boys?|girls?))',
        r'(?:mom|mum|mother|dad|father|parent)\s+of\s+(\d+)(?!\s+(?:year))',  
    ]
    
    # Baby and family emojis
    baby_emoji_pattern = r'[👶🍼](?:\U0001F3FB|\U0001F3FC|\U0001F3FD|\U0001F3FE|\U0001F3FF)?'
    all_child_emoji_pattern = r'[👶🍼🧒👦👧🧑👸🤴👨👩](?:\U0001F3FB|\U0001F3FC|\U0001F3FD|\U0001F3FE|\U0001F3FF)?'
    emoji_matches = re.findall(all_child_emoji_pattern, bio_str)
    
    # Classify each emoji
    emoji_types = ['m' if re.match(baby_emoji_pattern, e) else 'y' for e in emoji_matches]

    # Family emoji clusters (👨‍👩‍👧‍👦 etc.)
    family_emojis = ['👨‍👩‍👧‍👦', '👩‍👩‍👦', '👨‍👨‍👦', '👩‍👧', '👨‍👦', '👩‍👦']
    family_emoji_count = sum(bio_str.count(e) for e in family_emojis)
    total_emoji_count = len(emoji_matches) + family_emoji_count

    # Age extraction
    age_patterns = [
        r'(\d+)\s*(year|yr)s?\s*old',
        r'(\d+)\s*(month|mon)s?\s*old',
        r'ages?\s*(\d+)\s*(y|yr)?',
        r'(\d+)\s*(yo|y\.o\.)',
        r'(\d+)(m)\b', 
        r'(\d+)\s*(y)\b',  
        r'\b(\d{1,2})(yo)\s+', 
        r'ages?\s*(\d+)\s*(?:and|&)\s*(\d+)',
        r'#.*?(\d+)(yo|y\.o\.|year)', 
       r'\b(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:birth|bday|birthday)\b'

    ]

    num_children = None
    ages = []
    age_numbers = []

    # Check for comma-separated ages
    comma_ages_pattern = r'\b(\d{1,2}(?:\s*,\s*\d{1,2})+)\b'
    comma_ages_match = re.search(comma_ages_pattern, bio_str)
    
    if comma_ages_match:
        age_string = comma_ages_match.group(1)
        age_numbers = [a.strip() for a in age_string.split(',')]
        if emoji_types and len(emoji_types) == len(age_numbers):
            ages = [f"{n}{emoji_types[i]}" for i, n in enumerate(age_numbers)]
        else:
            ages = [f"{n}y" for n in age_numbers]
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
                        if unit in ['year', 'yr', 'yo', 'y.o.', 'y']:
                            ages.append(f"{num}y")
                        elif unit in ['month', 'mon', 'm']:
                            ages.append(f"{num}m")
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

    # Try number patterns
    if num_children is None:
        for pattern in num_patterns:
            match = re.search(pattern, bio_lower)
            if match:
                num_word = match.group(1)
                word_to_num = {
                    'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
                    'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10
                }
                num_children = word_to_num.get(num_word, num_word)
                break

    # Fallback: emoji count
    if num_children is None and total_emoji_count > 0:
        num_children = total_emoji_count

    # Detect twin/triplet mentions
    twin_keywords = ['twin', 'twins', 'triplet', 'triplets']
    has_twins = any(word in bio_lower for word in twin_keywords)

    # Deduplicate only if clearly one child or lack of emoji evidence — skip if twins/triplets mentioned
    if not has_twins and ((num_children in [None, 1]) or (total_emoji_count <= 1)):
        ages = list(dict.fromkeys(ages))

    # If one child but multiple distinct ages (noise from hashtags), keep one
    if (not has_twins) and (num_children == 1 or num_children is None) and len(ages) > 1:
        ages = ages[:1]

    return {
        'num_children': num_children,
        'children_ages': ', '.join(str(a) for a in ages) if ages else None
    }


#NORMALIZE AGES
def normalize_age(age_str):
    if pd.isna(age_str):
        return None
    
    result = []
    parts = re.split(r'[,\s]+', str(age_str).replace("and", ","))  # handle commas, spaces, and "and"
    
    for part in parts:
        part = part.strip().lower()
        if not part:
            continue
        
        num = re.findall(r'(\d+)', part)
        if not num:
            continue
        
        num = int(num[0])
        
        if 'm' in part or 'month' in part or 'mon' in part:
            result.append(round(num / 12, 2))  # fractional years
        else:
            result.append(num)  # years
    
    return ', '.join(str(r) for r in result) if result else None




def extract_contact_info(bio):
    if pd.isna(bio):
        return {'email': None, 'phone': None, "external_links": None, 'mentions': None}
    
    bio_str = str(bio)
    bio_lower = bio_str.lower()
    
    # Email pattern
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    email_match = re.search(email_pattern, bio_lower)
    email = email_match.group(0) if email_match else None
    
    # Phone pattern (simple version)
    phone_pattern = r'\b(?:\+65\s?)?[689]\d{7}\b'
    phone_match = re.search(phone_pattern, bio_lower)
    phone = phone_match.group(0) if phone_match else None
    
    # External links pattern
    link_pattern = r'(https?://[^\s]+|www\.[^\s]+)'
    links = re.findall(link_pattern, bio_lower)
    external_links = ', '.join(links) if links else None

    mention_pattern = r'[@#]\w+'  # both @ and # mentions
    mentions = re.findall(mention_pattern, bio_lower)

    return {
        'email': email,
        'phone': phone,
        'external_links': external_links,
        'mentions': mentions
    }


df = pd.read_excel('data/tiktok_NEW_merged.xlsx')


# Extract from bio
children_info_bio = df['bio'].apply(extract_children_info).apply(pd.Series)
contact_info_bio = df['bio'].apply(extract_contact_info).apply(pd.Series)

# Extract from caption/tags
children_info_caption = df['caption'].apply(extract_children_info).apply(pd.Series)
contact_info_caption = df['caption'].apply(extract_contact_info).apply(pd.Series)

# Use bio data, but fill None values with caption data
df['num_children'] = children_info_bio['num_children'].fillna(children_info_caption['num_children'])
df['age_children'] = children_info_bio['children_ages'].fillna(children_info_caption['children_ages'])
df['age_children'] = df['age_children'].apply(normalize_age)
df['email'] = contact_info_bio['email'].fillna(contact_info_caption['email'])
df['phone'] = contact_info_bio['phone'].fillna(contact_info_caption['phone'])
df['external_links'] = contact_info_bio['external_links'].fillna(contact_info_caption['external_links'])
df['mentions'] = contact_info_bio['mentions'].fillna(contact_info_caption['mentions'])
df.to_excel('data/tiktok_NEW_final.xlsx', index=False)

print("Processing complete! File saved'")