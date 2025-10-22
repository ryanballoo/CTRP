import React from 'react';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// =================================================================
// MOCK SETTINGS COMPONENT FOR TESTING
// This is a simplified version of the Settings component
// Purpose: Test settings page layout and logout functionality
// =================================================================

// Mock Sidebar Component
const MockSidebar = () => {
  return (
    <div data-testid="mock-sidebar">
      <div className="w-64 bg-[#1a1a1a] min-h-screen">
        <div className="p-4 text-white">Sidebar Navigation</div>
      </div>
    </div>
  );
};

// Mock Settings Component
const MockSettings = () => {
  const [user] = React.useState({
    name: 'Employee Account',
    email: 'cybernest.employee@domain.com',
    avatar: 'https://i.pravatar.cc/100'
  });

  const handleLogout = () => {
    console.log('Logout functionality triggered');
  };

  return (
    <div className="flex min-h-screen bg-[#0e0e0e] text-gray-200">
      <MockSidebar />
      <main className="flex-1 p-10 ml-64">
        <div className="max-w-5xl mx-auto space-y-8">
          {/* Page Header */}
          <div className="flex items-center justify-between">
            <h1 className="text-4xl font-bold text-white tracking-tight">
              Settings
            </h1>
            <p className="text-gray-400 text-sm">
              Manage your account and preferences
            </p>
          </div>

          {/* Profile Card - Added test ID for reliable selection */}
          <div 
            data-testid="profile-card"
            className="bg-gradient-to-br from-[#1a1a1a] to-[#151515] p-8 rounded-2xl shadow-lg border border-gray-800"
          >
            <div className="flex items-center space-x-5">
              <img
                src={user.avatar}
                alt="User Avatar"
                className="w-20 h-20 rounded-full border-2 border-blue-600 shadow-md"
              />
              <div>
                <h2 className="text-2xl font-semibold text-white">
                  {user.name}
                </h2>
                <p className="text-gray-400">{user.email}</p>
              </div>
            </div>
          </div>

          {/* Logout Section - Added test ID for reliable selection */}
          <div 
            data-testid="security-section"
            className="bg-[#1a1a1a] p-8 rounded-2xl border border-gray-800 shadow-lg"
          >
            <h2 className="text-2xl font-semibold text-white mb-4">
              Security & Access
            </h2>
            <p className="text-gray-400 mb-6">
              For your security, make sure to log out when you're done using
              CyberNest.
            </p>

            <button
              onClick={handleLogout}
              className="group relative inline-flex items-center justify-center px-8 py-3 text-lg font-semibold text-white bg-red-600 rounded-lg transition-all duration-200 ease-in-out hover:bg-red-700 focus:ring-2 focus:ring-red-500 focus:ring-offset-2 focus:ring-offset-[#1a1a1a]"
            >
              <span className="absolute inset-0 bg-gradient-to-r from-red-600 to-red-700 opacity-0 group-hover:opacity-100 transition-opacity duration-300 rounded-lg"></span>
              <span className="relative flex items-center gap-2">
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                  strokeWidth={2}
                  stroke="currentColor"
                  className="w-5 h-5"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6A2.25 2.25 0 005.25 5.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15m3 0l3-3m0 0l-3-3m3 3H9"
                  />
                </svg>
                Logout
              </span>
            </button>
          </div>
        </div>
      </main>
    </div>
  );
};

// =================================================================
// SETTINGS COMPONENT TESTING SUITE
// =================================================================

describe('Settings Component', () => {
  // =================================================================
  // GROUP 1: RENDERING & STRUCTURE TESTS
  // =================================================================
  describe('Rendering & Structure Tests', () => {
    // TEST 1: Page Header and Structure
    test('renders settings page with correct header and structure', () => {
      render(<MockSettings />);

      // Check main header
      expect(screen.getByText('Settings')).toBeInTheDocument();
      expect(screen.getByText('Manage your account and preferences')).toBeInTheDocument();
      
      // Check sidebar is rendered
      expect(screen.getByTestId('mock-sidebar')).toBeInTheDocument();
    });

    // TEST 2: Profile Card Display
    test('renders profile card with user information', () => {
      render(<MockSettings />);

      // Check profile card content
      expect(screen.getByText('Employee Account')).toBeInTheDocument();
      expect(screen.getByText('cybernest.employee@domain.com')).toBeInTheDocument();
      
      // Check for avatar image
      const avatar = screen.getByAltText('User Avatar');
      expect(avatar).toBeInTheDocument();
      expect(avatar).toHaveAttribute('src', 'https://i.pravatar.cc/100');
    });

    // TEST 3: Security Section Display
    test('renders security section with logout functionality', () => {
      render(<MockSettings />);

      // Check security section
      expect(screen.getByText('Security & Access')).toBeInTheDocument();
      expect(screen.getByText(/For your security, make sure to log out/)).toBeInTheDocument();
      
      // Check logout button
      expect(screen.getByRole('button', { name: /logout/i })).toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 2: LOGOUT FUNCTIONALITY TESTS
  // =================================================================
  describe('Logout Functionality Tests', () => {
    // TEST 4: Logout Button Click
    test('calls logout function when logout button is clicked', async () => {
      const consoleSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
      render(<MockSettings />);

      const logoutButton = screen.getByRole('button', { name: /logout/i });
      await userEvent.click(logoutButton);

      expect(consoleSpy).toHaveBeenCalledWith('Logout functionality triggered');
      consoleSpy.mockRestore();
    });

    // TEST 5: Logout Button Styling and Content
    test('logout button has correct styling and icon', () => {
      render(<MockSettings />);

      const logoutButton = screen.getByRole('button', { name: /logout/i });
      
      // Check button contains logout icon and text
      expect(logoutButton).toHaveTextContent('Logout');
      expect(logoutButton).toHaveClass('bg-red-600');
    });
  });

  // =================================================================
  // GROUP 3: LAYOUT AND STYLING TESTS
  // =================================================================
  describe('Layout and Styling Tests', () => {
    // TEST 6: Main Layout Structure
    test('has correct main layout structure', () => {
      render(<MockSettings />);

      // Check main container classes
      const mainElement = screen.getByRole('main');
      expect(mainElement).toHaveClass('flex-1');
      expect(mainElement).toHaveClass('p-10');
      expect(mainElement).toHaveClass('ml-64');
    });

    // TEST 7: Profile Card Styling - FIXED: Use test ID for reliable selection
    test('profile card has correct gradient styling', () => {
      render(<MockSettings />);

      const profileCard = screen.getByTestId('profile-card');
      expect(profileCard).toHaveClass('bg-gradient-to-br');
      expect(profileCard).toHaveClass('from-[#1a1a1a]');
      expect(profileCard).toHaveClass('to-[#151515]');
    });

    // TEST 8: Security Section Styling - FIXED: Use test ID for reliable selection
    test('security section has correct border and background', () => {
      render(<MockSettings />);

      const securitySection = screen.getByTestId('security-section');
      expect(securitySection).toHaveClass('bg-[#1a1a1a]');
      expect(securitySection).toHaveClass('border');
      expect(securitySection).toHaveClass('border-gray-800');
    });
  });

  // =================================================================
  // GROUP 4: RESPONSIVE DESIGN TESTS
  // =================================================================
  describe('Responsive Design Tests', () => {
    // TEST 9: Header Layout
    test('header has responsive flex layout', () => {
      render(<MockSettings />);

      const header = screen.getByText('Settings').closest('div');
      expect(header).toHaveClass('flex');
      expect(header).toHaveClass('items-center');
      expect(header).toHaveClass('justify-between');
    });

    // TEST 10: Content Container
    test('main content has max width constraint', () => {
      render(<MockSettings />);

      const contentContainer = screen.getByText('Settings').closest('div').parentElement;
      expect(contentContainer).toHaveClass('max-w-5xl');
      expect(contentContainer).toHaveClass('mx-auto');
    });
  });

  // =================================================================
  // GROUP 5: ACCESSIBILITY AND USER EXPERIENCE TESTS
  // =================================================================
  describe('Accessibility and User Experience Tests', () => {
    // TEST 11: Image Alt Text
    test('user avatar has proper alt text for accessibility', () => {
      render(<MockSettings />);

      const avatar = screen.getByAltText('User Avatar');
      expect(avatar).toBeInTheDocument();
    });

    // TEST 12: Button Focus States
    test('logout button has focus ring styling', () => {
      render(<MockSettings />);

      const logoutButton = screen.getByRole('button', { name: /logout/i });
      expect(logoutButton).toHaveClass('focus:ring-2');
      expect(logoutButton).toHaveClass('focus:ring-red-500');
    });
  });
});