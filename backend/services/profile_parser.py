import re
def extract_profile(text):

    profile = {}
    lower = text.lower()

    # ============================
    # Name
    # ============================

    first_line = text.split("\n")[0].strip()

    if len(first_line) < 40:

        profile["name"] = first_line

    else:

        profile["name"] = "Unknown"

    # ============================
    # Email
    # ============================

    email = re.search(

        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",

        text

    )

    profile["email"] = email.group(0) if email else ""

    # ============================
    # Phone
    # ============================

    phone = re.search(

        r"(\+91[- ]?)?[6-9]\d{9}",

        text

    )

    profile["phone"] = phone.group(0) if phone else ""

    # ============================
    # LinkedIn
    # ============================

    linkedin = re.search(

        r"(https?://)?(www\.)?linkedin\.com/in/[A-Za-z0-9_-]+",

        text,

        re.IGNORECASE

    )

    profile["linkedin"] = (

        linkedin.group(0)

        if linkedin

        else ""

    )

    # ============================
    # GitHub
    # ============================

    github = re.search(

        r"(https?://)?(www\.)?github\.com/[A-Za-z0-9_-]+",

        text,

        re.IGNORECASE

    )

    profile["github"] = (

        github.group(0)

        if github

        else ""

    )

    # ============================
    # Degree
    # ============================

    degree = "Unknown"

    if "b.tech" in lower:

        degree = "B.Tech"

    elif "bachelor of technology" in lower:

        degree = "B.Tech"

    elif "b.e" in lower:

        degree = "B.E"

    elif "mca" in lower:

        degree = "MCA"

    elif "b.sc" in lower:

        degree = "B.Sc"

    elif "bca" in lower:

        degree = "BCA"

    profile["degree"] = degree

    # ============================
    # Experience
    # ============================

    exp = re.search(

        r'(\d+)\+?\s*(year|years)',

        lower

    )

    if exp:

        profile["experience"] = int(

            exp.group(1)

        )

    else:

        profile["experience"] = 0

    # ============================
    # Certifications
    # ============================

    certifications = [

        "aws",

        "azure",

        "gcp",

        "infosys",

        "oracle",

        "google",

        "coursera",

        "udemy"

    ]

    found = []

    for cert in certifications:

        if cert in lower:

            found.append(

                cert.upper()

            )

    profile["certifications"] = found

    # ============================
    # Projects
    # ============================

    keywords = [

        "project",

        "developed",

        "built",

        "implemented"

    ]

    count = 0

    for word in keywords:

        count += lower.count(word)

    profile["projects"] = count

    # ============================
    # Resume Strength
    # ============================

    strength = 0

    if profile["degree"] != "Unknown":

        strength += 20

    if profile["email"]:

        strength += 10

    if profile["phone"]:

        strength += 10

    if profile["linkedin"]:

        strength += 10

    if profile["github"]:

        strength += 10

    if profile["projects"] >= 2:

        strength += 20

    if len(profile["certifications"]) >= 1:

        strength += 20

    profile["resume_strength"] = strength

    return profile