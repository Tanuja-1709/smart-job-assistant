def predict(description):

    description = description.lower()

    hard_words = [
        "microservices",
        "system design",
        "kubernetes",
        "docker",
        "aws"
    ]

    medium_words = [
        "django",
        "react",
        "spring",
        "api"
    ]

    for word in hard_words:

        if word in description:
            return "Hard"

    for word in medium_words:

        if word in description:
            return "Medium"

    return "Easy"