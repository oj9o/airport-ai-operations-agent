print("Airport Operations Report Prototype")

def generate_operational_summary(issue):
    summary = f"""
    Operational Summary Report

    Issue:
    {issue}

    Example follow-up checklist:
    - Notify airport operations teams
    - Inform passengers proactively
    - Monitor operational delays
    - Escalate if disruption increases

    Status:
    Draft for review.
    """

    return summary


issue = "Flight delayed due to weather conditions"

result = generate_operational_summary(issue)

print(result)
