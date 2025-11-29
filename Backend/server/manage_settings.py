#!/usr/bin/env python
"""
Django Settings Management Utility for CyberNest Backend

A production-ready utility for managing Django settings environment variables
across development and testing workflows. Designed to work from the
Backend/server/ directory with proper path resolution.

Features:
- Cross-platform environment variable management
- Status reporting and validation
- Clear command interface with helpful error messages
- Integration with development and testing workflows
- Comprehensive help and usage information

Usage:
    python server/manage_settings.py status
    python server/manage_settings.py dev
    python server/manage_settings.py test
    python server/manage_settings.py clear
    # or from the server directory:
    cd server && python manage_settings.py status
"""

import os
import sys
from pathlib import Path


class SettingsManager:
    """Django settings environment variable manager with production features."""
    
    def __init__(self):
        """Initialize the settings manager with proper path resolution."""
        # Get the directory containing this script (Backend/server/)
        self.script_dir = Path(__file__).resolve().parent
        
        # Calculate the Backend directory (one level up from server/)
        self.backend_dir = self.script_dir.parent
        
        # Path to manage.py (should be in Backend/)
        self.manage_py_path = self.backend_dir / "manage.py"
        
        # Available Django settings modules
        self.settings_modules = {
            'dev': 'Backend.settings',
            'test': 'Backend.test_settings'
        }
        
        # Validate directory structure
        self._validate_directory_structure()
    
    def _validate_directory_structure(self):
        """Validate that we can locate the required Django files."""
        if not self.manage_py_path.exists():
            print("❌ Error: Cannot locate Django project structure")
            print(f"   Expected manage.py location: {self.manage_py_path}")
            print(f"   Current script location: {self.script_dir}")
            print(f"   Backend directory: {self.backend_dir}")
            print("")
            print("💡 Make sure you're running this script from the correct location:")
            print("   python server/manage_settings.py  # from Backend directory")
            print("   python manage_settings.py         # from Backend/server directory")
            sys.exit(1)
    
    def show_help(self):
        """Display comprehensive usage instructions and examples."""
        print("🔧 Django Settings Manager")
        print("=" * 50)
        print("Usage: python server/manage_settings.py <command>")
        print("")
        print("📋 Available Commands:")
        print("-" * 50)
        print("  dev     - Set to Backend.settings (development)")
        print("  test    - Set to Backend.test_settings (testing)")
        print("  clear   - Remove settings override")
        print("  status  - Show current settings configuration")
        print("  help    - Show this help message")
        
        print("\n💡 Usage Examples:")
        print("  python server/manage_settings.py dev      # Configure for development")
        print("  python server/manage_settings.py status   # Check current settings")
        print("  python server/manage_settings.py clear    # Clear environment override")
        
        print("\n🔄 Workflow Integration:")
        print("  # Development workflow")
        print("  python server/manage_settings.py dev")
        print("  python server/dev_server.py")
        print("")
        print("  # Testing workflow")
        print("  python server/manage_settings.py test")
        print("  python run_tests.py all")
        
        print("\n📝 Notes:")
        print("  • Development server: Uses Backend.settings by default")
        print("  • Test runner: Automatically uses Backend.test_settings")
        print("  • This utility provides manual override capability")
        print("  • Environment variables persist for the current terminal session")
        
        print(f"\n📍 Project Structure:")
        print(f"  Backend Directory: {self.backend_dir}")
        print(f"  Server Scripts: {self.script_dir}")
        print(f"  Django manage.py: {self.manage_py_path}")
    
    def set_development_settings(self):
        """Configure Django for development environment."""
        os.environ['DJANGO_SETTINGS_MODULE'] = self.settings_modules['dev']
        
        print("✅ Django settings configured for development")
        print(f"   Settings Module: {self.settings_modules['dev']}")
        print("   🚀 Ready for development server")
        print("")
        print("💡 Next steps:")
        print("   python server/dev_server.py          # Start development server")
        print("   python manage.py runserver           # Alternative server start")
        print("   python server/manage_settings.py status  # Verify configuration")
    
    def set_test_settings(self):
        """Configure Django for testing environment."""
        os.environ['DJANGO_SETTINGS_MODULE'] = self.settings_modules['test']
        
        print("✅ Django settings configured for testing")
        print(f"   Settings Module: {self.settings_modules['test']}")
        print("   🧪 Ready for test execution")
        print("")
        print("💡 Next steps:")
        print("   python run_tests.py all              # Run all tests")
        print("   python run_tests.py login            # Run login tests")
        print("   python server/manage_settings.py status  # Verify configuration")
    
    def clear_settings_override(self):
        """Remove Django settings environment variable override."""
        if 'DJANGO_SETTINGS_MODULE' in os.environ:
            removed_setting = os.environ['DJANGO_SETTINGS_MODULE']
            del os.environ['DJANGO_SETTINGS_MODULE']
            
            print("✅ Django settings environment variable cleared")
            print(f"   Removed: {removed_setting}")
            print("   🎯 Django will use default settings (Backend.settings)")
        else:
            print("ℹ️  No Django settings environment variable was set")
            print("   🎯 Django will use default settings (Backend.settings)")
        
        print("")
        print("💡 Default behavior:")
        print("   Development server: Backend.settings")
        print("   Test runner: Backend.test_settings (automatic)")
    
    def show_status(self):
        """Display current Django settings configuration and environment info."""
        current_setting = os.environ.get('DJANGO_SETTINGS_MODULE', 'Not set')
        
        print("📊 Django Settings Configuration Status")
        print("=" * 55)
        
        # Environment variable status
        if current_setting == 'Not set':
            print("  Environment Variable: Not set")
            print("  Default Behavior: Backend.settings")
            print("  🚀 Ready for development server")
            status_icon = "🎯"
            status_text = "Using default configuration"
        elif current_setting == self.settings_modules['dev']:
            print(f"  Environment Variable: {current_setting}")
            print("  🚀 Configured for development server")
            status_icon = "✅"
            status_text = "Development configuration active"
        elif current_setting == self.settings_modules['test']:
            print(f"  Environment Variable: {current_setting}")
            print("  🧪 Configured for testing")
            status_icon = "✅"
            status_text = "Testing configuration active"
        else:
            print(f"  Environment Variable: {current_setting}")
            print("  ⚠️  Custom/unknown settings module")
            status_icon = "⚠️"
            status_text = "Custom configuration detected"
        
        # Project structure info
        print(f"\n📍 Project Information:")
        print(f"  Backend Directory: {self.backend_dir}")
        print(f"  Server Scripts: {self.script_dir}")
        print(f"  Django Project: {self.manage_py_path.parent.name}")
        
        # Available actions
        print(f"\n🔧 Available Actions:")
        if current_setting != self.settings_modules['dev']:
            print("  python server/manage_settings.py dev    # Switch to development")
        if current_setting != self.settings_modules['test']:
            print("  python server/manage_settings.py test   # Switch to testing")
        if current_setting != 'Not set':
            print("  python server/manage_settings.py clear  # Clear override")
        
        # Workflow suggestions
        print(f"\n💡 Recommended Workflow:")
        if current_setting in ['Not set', self.settings_modules['dev']]:
            print("  python server/dev_server.py             # Start development server")
        if current_setting == self.settings_modules['test']:
            print("  python run_tests.py all                 # Execute test suite")
        
        print(f"\n{status_icon} Status: {status_text}")
    
    def run(self, command):
        """Execute the specified settings management command."""
        command = command.lower()
        
        if command in ['help', '-h', '--help']:
            self.show_help()
            return 0
        
        elif command == 'dev':
            self.set_development_settings()
            return 0
        
        elif command == 'test':
            self.set_test_settings()
            return 0
        
        elif command == 'clear':
            self.clear_settings_override()
            return 0
        
        elif command == 'status':
            self.show_status()
            return 0
        
        else:
            print(f"❌ Unknown command: {command}")
            print(f"Available commands: dev, test, clear, status, help")
            print("")
            print("💡 Quick help:")
            print("  python server/manage_settings.py help")
            return 1


def main():
    """Main entry point for the Django settings management utility."""
    manager = SettingsManager()
    
    # Parse command line arguments
    if len(sys.argv) < 2:
        manager.show_help()
        return 1
    
    command = sys.argv[1]
    return manager.run(command)


if __name__ == "__main__":
    sys.exit(main())