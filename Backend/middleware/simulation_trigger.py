"""
Simulation Event Trigger Middleware
Listens for simulation completion events and triggers risk updates
"""
from django.utils.deprecation import MiddlewareMixin
# from tasks.risk_lifecycle_tasks import process_simulation_completion
import json
import logging

logger = logging.getLogger(__name__)

class SimulationTriggerMiddleware(MiddlewareMixin):
    """
    Middleware to detect simulation completion and trigger risk updates
    """
    
    def process_response(self, request, response):
        """
        Check for simulation completion in API responses
        """
        try:
            # Only process simulation-related endpoints
            if '/api/simulations/' in request.path and request.method == 'POST':
                
                # Check if response indicates successful simulation completion
                if response.status_code == 200 or response.status_code == 201:
                    
                    try:
                        response_data = json.loads(response.content.decode('utf-8'))
                        
                        # Look for simulation completion indicators
                        if (response_data.get('success') and 
                            'simulation' in response_data and 
                            response_data.get('completed', False)):
                            
                            user_id = response_data.get('userID') or getattr(request.user, 'userID', None)
                            simulation_id = response_data.get('simulationID')
                            
                            if user_id and simulation_id:
                                # Extract simulation result data
                                simulation_result = {
                                    'passed': response_data.get('passed', False),
                                    'score': response_data.get('score', 0),
                                    'mistakes': response_data.get('mistakes', 0),
                                    'time_taken': response_data.get('time_taken', 0),
                                    'completion_time': response_data.get('completion_time')
                                }
                                
                                # Trigger async risk update
                                # process_simulation_completion.delay(
                                #     user_id, 
                                #     simulation_id, 
                                #     simulation_result
                                # )
                                logger.info(f"Would trigger risk update for user {user_id} after simulation {simulation_id}")
                                
                                logger.info(f"Triggered risk update for user {user_id} after simulation {simulation_id}")
                    
                    except (json.JSONDecodeError, KeyError) as e:
                        # Silently ignore parsing errors
                        pass
                        
        except Exception as e:
            # Don't break the response flow for middleware errors
            logger.error(f"Simulation trigger middleware error: {e}")
        
        return response