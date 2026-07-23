roadmap = {

"power bi":"3 weeks",

"tableau":"2 weeks",

"excel":"1 week",

"django":"2 weeks"

}

def recommend_skill(missing):

    if len(missing)==0:

        return "No Skill Gap"

    skill = missing[0]

    return {

        "skill":skill,

        "time":roadmap.get(
            skill,
            "Unknown"
        )
    }