print("Airport AI Operations Assistant")

def generate_operational_summary(issue):
    summary = f"""
    Operational Summary Report

    Issue:
    {issue}

    AI Recommendation:
    - Notify airport operations teams
    - Inform passengers proactively
    - Monitor operational delays
    - Escalate if disruption increases

    Status:
    AI-generated operational assistance completed.
    """

    return summary


issue = "Flight delayed due to weather conditions"

result = generate_operational_summary(issue)

print(result)