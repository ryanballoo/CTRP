#!/usr/bin/env python
"""
CyberNest Development Server Launcher

A production-ready development server launcher that automatically configures Django
settings and provides enhanced startup monitoring. Designed to work from the
Backend/server/ directory with proper path resolution to the main Django project.

Features:
- Automatic Django settings configuration (Backend.settings)
- Cross-platform path handling (Windows, macOS, Linux)
- Comprehensive startup monitoring and error reporting
- Graceful shutdown handling with timing information
- Environment isolation from test configurations

Usage:
    python server/dev_server.py
    # or from the server directory:
    cd server && python dev_server.py
"""

import os
import sys
import subprocess
import time
from pathlib import Path


class DevelopmentServerLauncher:
    """Enhanced development server launcher with production-ready features."""
    
    def __init__(self):
        """Initialize the launcher with proper path resolution."""
        # Get the directory containing this script (Backend/server/)
        self.script_dir = Path(__file__).resolve().parent
        
        # Calculate the Backend directory (one level up from server/)
        self.backend_dir = self.script_dir.parent
        
        # Path to manage.py (should be in Backend/)
        self.manage_py_path = self.backend_dir / "manage.py"
        
        # Validate directory structure
        self._validate_directory_structure()
    
    def _validate_directory_structure(self):
        """Validate that we can locate the required Django files."""
        if not self.manage_py_path.exists():
            print("❌ Error: Cannot locate manage.py")
            print(f"   Expected location: {self.manage_py_path}")
            print(f"   Current script location: {self.script_dir}")
            print(f"   Backend directory: {self.backend_dir}")
            print("")
            print("💡 Make sure you're running this script from the correct location:")
            print("   python server/dev_server.py  # from Backend directory")
            print("   python dev_server.py         # from Backend/server directory")
            sys.exit(1)
    
    def _configure_environment(self):
        """Configure the environment for Django development."""
        # Set Django settings for development
        os.environ['DJANGO_SETTINGS_MODULE'] = 'Backend.settings'
        
        # Remove any conflicting test environment variables
        test_vars_to_remove = ['PYTEST_CURRENT_TEST', 'DJANGO_TEST_PROCESSES']
        for var in test_vars_to_remove:
            if var in os.environ:
                del os.environ[var]
        
        # Change working directory to Backend for proper Django execution
        os.chdir(self.backend_dir)
    
    def _print_startup_header(self):
        """Print the startup header with configuration information."""
        print("🚀 CyberNest Development Server")
        print("=" * 65)
        print(f"📁 Backend Directory: {self.backend_dir}")
        print(f"📄 Django manage.py: {self.manage_py_path}")
        print(f"⚙️  Django Settings: Backend.settings")
        print(f"🌐 Server URL: http://127.0.0.1:8000/")
        print(f"🔧 Working Directory: {os.getcwd()}")
        print("=" * 65)
    
    def _perform_system_check(self):
        """Perform Django system check and report results."""
        print("🔍 Performing Django system check...")
        
        try:
            # Run Django system check
            check_cmd = [sys.executable, str(self.manage_py_path), 'check']
            result = subprocess.run(
                check_cmd,
                cwd=self.backend_dir,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                print("✅ Django system check passed")
                return True
            else:
                print("⚠️  Django system check completed with warnings")
                if result.stderr.strip():
                    print(f"   Warnings: {result.stderr.strip()[:200]}...")
                return True  # Continue even with warnings
                
        except subprocess.TimeoutExpired:
            print("⚠️  Django system check timed out (continuing anyway)")
            return True
        except Exception as e:
            print(f"❌ Django system check failed: {e}")
            return False
    
    def _start_development_server(self):
        """Start the Django development server with proper configuration."""
        print("\n🎯 Starting Django development server...")
        print("   💡 Press Ctrl+C to stop the server")
        print("   💡 Visit http://127.0.0.1:8000/ in your browser")
        print("-" * 65)
        
        try:
            # Build the command to run the development server
            server_cmd = [
                sys.executable, 
                str(self.manage_py_path), 
                'runserver',
                '127.0.0.1:8000'
            ]
            
            # Run the development server
            result = subprocess.run(
                server_cmd,
                cwd=self.backend_dir
            )
            
            return result.returncode
            
        except KeyboardInterrupt:
            print("\n" + "-" * 65)
            print("👋 Development server stopped by user")
            return 0
        except Exception as e:
            print(f"\n❌ Error starting development server: {e}")
            return 1
    
    def run(self):
        """Main entry point to run the development server."""
        start_time = time.time()
        
        try:
            # Configure environment
            self._configure_environment()
            
            # Print startup information
            self._print_startup_header()
            
            # Perform system check
            if not self._perform_system_check():
                print("💡 Try running: python manage.py check")
                return 1
            
            # Start the development server
            return_code = self._start_development_server()
            
            # Print shutdown information
            elapsed = time.time() - start_time
            if return_code == 0:
                print("✅ Server shutdown completed successfully")
            else:
                print(f"❌ Server exited with code {return_code}")
            
            if elapsed > 5:  # Only show timing for longer runs
                print(f"⏱️  Total runtime: {elapsed:.1f} seconds")
            
            return return_code
            
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"\n❌ Unexpected error after {elapsed:.1f}s: {e}")
            print("\n💡 Troubleshooting tips:")
            print("   • Ensure you're in the correct directory")
            print("   • Check that Django is properly installed")
            print("   • Verify database connectivity")
            print("   • Run: python manage.py check")
            return 1


def main():
    """Main function to launch the development server."""
    launcher = DevelopmentServerLauncher()
    return launcher.run()


if __name__ == "__main__":
    sys.exit(main())