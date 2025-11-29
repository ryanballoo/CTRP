#backend/database/mongo_connection.py
import sys, os 
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pymongo import MongoClient 
import django
from django.conf import settings

# Detect test environment early to prevent any real MongoDB connections during testing
def is_testing():
    """Detect if we're running in a test environment"""
    # Check command line arguments
    cmd_line_tests = (
        'test' in sys.argv or 
        'pytest' in sys.modules or 
        any('test' in arg.lower() for arg in sys.argv) or
        len(sys.argv) > 1 and sys.argv[1] == 'test' or
        any('test_settings' in arg for arg in sys.argv)
    )
    
    # Check environment variables
    env_tests = (
        'TESTING' in os.environ or
        os.environ.get('DJANGO_SETTINGS_MODULE', '').endswith('test_settings')
    )
    
    # Check if Django is configured and using test settings
    django_test_check = False
    try:
        from django.conf import settings as django_settings
        if django_settings.configured:
            # Check if we're using test settings module
            settings_module = os.environ.get('DJANGO_SETTINGS_MODULE', '')
            django_test_check = (
                'test_settings' in settings_module or
                getattr(django_settings, 'TESTING', False)
                # REMOVED SQLite check - SQLite is used in production for Django ORM, MongoDB for analytics
            )
    except:
        pass
    
    return cmd_line_tests or env_tests or django_test_check

# Allow explicit production mode override
FORCE_PRODUCTION_MODE = os.environ.get('FORCE_REAL_MONGO', '').lower() in ('true', '1', 'yes')

# Force test mode based on multiple reliable indicators
FORCE_TEST_MODE = (
    # Most reliable: pytest is imported
    'pytest' in sys.modules or
    # Django test settings environment variable
    os.environ.get('DJANGO_SETTINGS_MODULE', '').endswith('test_settings') or
    # Pytest config file exists (we're in test project)
    os.path.exists(os.path.join(os.path.dirname(__file__), '..', '..', 'pytest.ini')) or
    # Manual override for safety
    os.environ.get('FORCE_MOCK_MONGO', '').lower() in ('true', '1', 'yes')
) and not FORCE_PRODUCTION_MODE  # Override test mode if explicitly forced to production

# Debug: Uncomment these lines if you need to debug test detection
# print(f"DEBUG: sys.argv = {sys.argv}")
# print(f"DEBUG: os.environ.get('DJANGO_SETTINGS_MODULE') = {os.environ.get('DJANGO_SETTINGS_MODULE')}")
# print(f"DEBUG: is_testing() = {is_testing()}")
# print(f"DEBUG: FORCE_TEST_MODE = {FORCE_TEST_MODE}")

# If we're testing, immediately create mock and skip all real connections
if is_testing() or FORCE_TEST_MODE:
    print("🧪 TEST MODE: Using mock MongoDB (no real database connections)")
    from unittest.mock import MagicMock
    
    # Create comprehensive mock database
    db = MagicMock()
    mock_collection = MagicMock()
    client = MagicMock()
    
    # Configure mock collection methods
    mock_collection.create_index = MagicMock()
    mock_collection.insert_one = MagicMock(return_value=MagicMock(inserted_id="mock_id"))
    mock_collection.find_one = MagicMock(return_value=None)
    mock_collection.update_one = MagicMock(return_value=MagicMock(modified_count=1))
    mock_collection.delete_one = MagicMock(return_value=MagicMock(deleted_count=1))
    mock_collection.find = MagicMock(return_value=[])
    mock_collection.count_documents = MagicMock(return_value=0)
    
    # Configure database mock methods  
    db.__getitem__ = MagicMock(return_value=mock_collection)
    db.list_collection_names = MagicMock(return_value=[])
    db.create_collection = MagicMock(return_value=mock_collection)
    
    # Set mock values for settings (won't be used in tests anyway)
    MONGO_URI = "mock://localhost:27017"
    MONGO_DB_NAME = "mock_test_db"
    
else:
    # Production/development environment - get real settings and connect
    # Try to get MongoDB settings from Django configuration
    try:
        if not settings.configured:
            # If Django settings aren't configured, configure them
            os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
            django.setup()
        
        MONGO_URI = getattr(settings, 'MONGO_URI', "mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/")
        MONGO_DB_NAME = getattr(settings, 'MONGO_DB_NAME', "ctrp_db")
    except Exception as e:
        # Fallback if Django settings aren't available
        MONGO_URI = "mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/"
        MONGO_DB_NAME = "ctrp_db"

    # Now attempt real MongoDB connection (only in production/development)
    try:
        #creating the client connection 
        client = MongoClient(MONGO_URI)

        #chooses the database and will create it if it doesn't exist
        db = client[MONGO_DB_NAME]

        #test document to forcefully create the DB
        test_collection = db["test_collection"]
        test_doc = {"message": "Hello CTRP!", "status": "successful creation"}
        test_collection.insert_one(test_doc)

        print("Successfully connected to MongoDB Atlas!")
    except Exception as e:
        print("Error connecting to MongoDB Atlas:", e)
        print("Creating mock database object as fallback")
        
        # Create fallback mock for any connection failure
        from unittest.mock import MagicMock
        
        db = MagicMock()
        mock_collection = MagicMock()
        client = MagicMock()
        
        # Configure mock collection methods
        mock_collection.create_index = MagicMock()
        mock_collection.insert_one = MagicMock(return_value=MagicMock(inserted_id="mock_id"))
        mock_collection.find_one = MagicMock(return_value=None)
        mock_collection.update_one = MagicMock(return_value=MagicMock(modified_count=1))
        mock_collection.delete_one = MagicMock(return_value=MagicMock(deleted_count=1))
        mock_collection.find = MagicMock(return_value=[])
        mock_collection.count_documents = MagicMock(return_value=0)
        
        # Configure database mock methods  
        db.__getitem__ = MagicMock(return_value=mock_collection)
        db.list_collection_names = MagicMock(return_value=[])
        db.create_collection = MagicMock(return_value=mock_collection) 



