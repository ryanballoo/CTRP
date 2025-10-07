"""
Run full simulation: guided settings + admin prompt
"""

from .email_generator import SimulationEmailGenerator

# Create generator instance
email_gen = SimulationEmailGenerator()

def launch_simulation(department, difficulty, risk_level, goal, custom_prompt=""):
    """
    Generates simulation email from admin input
    """
    email = email_gen.generate_email(
        department=department,
        difficulty=difficulty,
        risk_level=risk_level,
        goal=goal,
        custom_prompt=custom_prompt
    )
    return email

# Example usage
if __name__ == "__main__":
    department = "Finance"
    difficulty = "ADVANCED"
    risk_level = "HIGH"
    goal = "Credential Harvesting"
    custom_prompt = "Make it urgent but safe, simulate vendor payment verification."

    result = launch_simulation(department, difficulty, risk_level, goal, custom_prompt)
    print("=== Generated Simulation Email ===")
    print("Subject:", result["subject"])
    print("Body:\n", result["body"])
    print("Metadata:", result["metadata"])
