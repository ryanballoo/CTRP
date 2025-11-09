"""
Django Signals for Simulation Events
"""
from django.dispatch import Signal, receiver
from .risk_integration import trigger_risk_update_on_simulation, trigger_risk_update_on_training
import logging

logger = logging.getLogger(__name__)

# Custom signals for simulation events
simulation_completed = Signal()
training_completed = Signal()

@receiver(simulation_completed)
def handle_simulation_completion(sender, user_id, simulation_id, simulation_result, **kwargs):
    """
    Handle simulation completion signal
    """
    try:
        logger.info(f"Received simulation completion signal for user {user_id}")
        result = trigger_risk_update_on_simulation(user_id, simulation_id, simulation_result)
        logger.info(f"Risk update triggered: {result}")
    except Exception as e:
        logger.error(f"Error handling simulation completion: {e}")

@receiver(training_completed)
def handle_training_completion(sender, user_id, training_module, completion_data, **kwargs):
    """
    Handle training completion signal
    """
    try:
        logger.info(f"Received training completion signal for user {user_id}")
        result = trigger_risk_update_on_training(user_id, training_module, completion_data)
        logger.info(f"Risk update triggered: {result}")
    except Exception as e:
        logger.error(f"Error handling training completion: {e}")

def emit_simulation_completed(user_id, simulation_id, simulation_result):
    """
    Emit simulation completed signal
    """
    simulation_completed.send(
        sender=None,
        user_id=user_id,
        simulation_id=simulation_id,
        simulation_result=simulation_result
    )

def emit_training_completed(user_id, training_module, completion_data):
    """
    Emit training completed signal
    """
    training_completed.send(
        sender=None,
        user_id=user_id,
        training_module=training_module,
        completion_data=completion_data
    )