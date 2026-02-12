THRESHOLD = 40  # percent

def check_eligibility(score_dict):
    return score_dict["final_percent"] >= THRESHOLD
