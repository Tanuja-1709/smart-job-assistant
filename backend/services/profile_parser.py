import re

def extract_profile(text):

    profile = {}

    text = text.lower()

    if "b.tech" in text:
        profile["degree"] = "b.tech"

    elif "b.e" in text:
        profile["degree"] = "b.e"

    elif "mca" in text:
        profile["degree"] = "mca"

    else:
        profile["degree"] = "unknown"

    exp_match = re.search(
        r'(\d+)\+?\s*years',
        text
    )

    if exp_match:
        profile["experience"] = int(
            exp_match.group(1)
        )
    else:
        profile["experience"] = 0

    return profile