from celery import shared_task
import time

@shared_task
def run_simulation_task(simulationID, targetUsers):
    """
    Background task to run a simulation.
    Currently, it just waits and logs results for demo purposes.
    """
    for user in targetUsers:
        # simulate work
        time.sleep(2)
        print(f"Simulation {simulationID} completed for {user}")
    
    # TODO: Hook for SIEM logging
    return f"Simulation {simulationID} processed for {len(targetUsers)} users"