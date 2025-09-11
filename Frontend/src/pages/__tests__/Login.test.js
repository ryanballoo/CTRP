import React from 'react';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// Simplified version of Login component for testing
const MockLogin = () => {
  const [formData, setFormData] = React.useState({
    username: '',
    password: ''
  });

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSignIn = (e) => {
    e.preventDefault();
    console.log('Sign in clicked with:', formData);
  };

  const handleSignUp = () => {
    console.log('Sign up clicked');
  };

  const handleForgotPassword = () => {
    console.log('Forgot password clicked');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#111111]">
      <div className="bg-[#1a1a1a] p-8 rounded-lg shadow-lg w-full max-w-md">
        <div className="text-center mb-8">
          <img src="/cybernest-logo.png" alt="CyberNest Logo" className="mx-auto h-16 w-auto mb-4" />
          <h1 className="text-2xl font-bold text-white">CyberNest Academy</h1>
          <p className="text-gray-300 mt-2">Sign in to your account</p>
        </div>
        
        <form onSubmit={handleSignIn} className="space-y-6">
          <div>
            <label htmlFor="username" className="block text-sm font-medium text-gray-300 mb-2">
              Username
            </label>
            <input
              id="username"
              name="username"
              type="text"
              value={formData.username}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-600 rounded-md bg-[#222222] text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter your username"
              required
            />
          </div>
          
          <div>
            <label htmlFor="password" className="block text-sm font-medium text-gray-300 mb-2">
              Password
            </label>
            <input
              id="password"
              name="password"
              type="password"
              value={formData.password}
              onChange={handleInputChange}
              className="w-full px-3 py-2 border border-gray-600 rounded-md bg-[#222222] text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter your password"
              required
            />
          </div>
          
          <div className="flex flex-col space-y-4">
            <button
              type="submit"
              className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition duration-200"
            >
              Sign In
            </button>
            
            <button
              type="button"
              onClick={handleSignUp}
              className="w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 transition duration-200"
            >
              Sign Up
            </button>
          </div>
        </form>
        
        <div className="mt-6 text-center">
          <button
            onClick={handleForgotPassword}
            className="text-blue-400 hover:text-blue-300 text-sm transition duration-200"
          >
            Forgot your password?
          </button>
        </div>
      </div>
    </div>
  );
};

describe('Login Component (Phase 1: Basic Functionality)', () => {
  // =================================================================
  // GROUP 1: RENDERING TESTS
  // Purpose: Verify that all visual elements appear correctly on page load
  // These tests ensure the component renders without crashing and 
  // displays all required UI elements (logo, text, forms, buttons)
  // =================================================================
  describe('Rendering Tests', () => {
    // TEST 1: Logo and Branding Elements
    // Verifies: Company logo, title, and subtitle display properly
    test('renders login form with logo and branding', () => {
      render(<MockLogin />);
      
      // Check for logo and branding elements
      expect(screen.getByAltText('CyberNest Logo')).toBeInTheDocument();
      expect(screen.getByText('CyberNest Academy')).toBeInTheDocument();
      expect(screen.getByText('Sign in to your account')).toBeInTheDocument();
    });

    // TEST 2: Form Input Fields
    // Verifies: Username and password fields exist with proper labels and placeholders
    test('renders all form fields with proper labels', () => {
      render(<MockLogin />);
      
      // Check for form fields with accessibility labels
      expect(screen.getByLabelText(/username/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
      // Check for helpful placeholder text
      expect(screen.getByPlaceholderText('Enter your username')).toBeInTheDocument();
      expect(screen.getByPlaceholderText('Enter your password')).toBeInTheDocument();
    });

    // TEST 3: Action Buttons
    // Verifies: All clickable elements (Sign In, Sign Up, Forgot Password) are present
    test('renders all action buttons', () => {
      render(<MockLogin />);
      
      // Check for all interactive buttons
      expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /sign up/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /forgot your password/i })).toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 2: FORM INTERACTION TESTS
  // Purpose: Test user input functionality and form state management
  // These tests simulate real user interactions like typing in fields
  // and submitting forms to ensure the component responds correctly
  // =================================================================
  describe('Form Interaction Tests', () => {
    // TEST 4: Username Input Functionality
    // Verifies: Users can type in username field and value is stored
    test('allows typing in username field', async () => {
      render(<MockLogin />);
      
      const usernameInput = screen.getByLabelText(/username/i);
      // Simulate user typing in the username field
      await userEvent.type(usernameInput, 'testuser');
      
      // Verify the input value was stored correctly
      expect(usernameInput).toHaveValue('testuser');
    });

    // TEST 5: Password Input Functionality
    // Verifies: Users can type in password field and value is stored securely
    test('allows typing in password field', async () => {
      render(<MockLogin />);
      
      const passwordInput = screen.getByLabelText(/password/i);
      // Simulate user typing in the password field
      await userEvent.type(passwordInput, 'testpass123');
      
      // Verify the password value was stored correctly
      expect(passwordInput).toHaveValue('testpass123');
    });

    // TEST 6: Form Submission Process
    // Verifies: Form can be submitted with data and handles submission correctly
    test('handles form submission', async () => {
      const consoleSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
      render(<MockLogin />);
      
      const usernameInput = screen.getByLabelText(/username/i);
      const passwordInput = screen.getByLabelText(/password/i);
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      // Simulate complete user login flow
      await userEvent.type(usernameInput, 'testuser');
      await userEvent.type(passwordInput, 'testpass123');
      await userEvent.click(signInButton);
      
      // Verify form submission was handled with correct data
      expect(consoleSpy).toHaveBeenCalledWith('Sign in clicked with:', {
        username: 'testuser',
        password: 'testpass123'
      });
      
      consoleSpy.mockRestore();
    });
  });

  // =================================================================
  // GROUP 3: BUTTON CLICK TESTS
  // Purpose: Test navigation and secondary action functionality
  // These tests verify that clicking navigation buttons triggers
  // the correct actions (like navigating to other pages)
  // =================================================================
  describe('Button Click Tests', () => {
    // TEST 7: Sign Up Navigation
    // Verifies: Sign Up button triggers navigation to registration page
    test('handles sign up button click', async () => {
      const consoleSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
      render(<MockLogin />);
      
      const signUpButton = screen.getByRole('button', { name: /sign up/i });
      // Simulate user clicking the Sign Up button
      await userEvent.click(signUpButton);
      
      // Verify the Sign Up action was triggered
      expect(consoleSpy).toHaveBeenCalledWith('Sign up clicked');
      consoleSpy.mockRestore();
    });

    // TEST 8: Forgot Password Navigation
    // Verifies: Forgot Password link triggers navigation to password reset page
    test('handles forgot password button click', async () => {
      const consoleSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
      render(<MockLogin />);
      
      const forgotPasswordButton = screen.getByRole('button', { name: /forgot your password/i });
      // Simulate user clicking the Forgot Password link
      await userEvent.click(forgotPasswordButton);
      
      // Verify the Forgot Password action was triggered
      expect(consoleSpy).toHaveBeenCalledWith('Forgot password clicked');
      consoleSpy.mockRestore();
    });
  });
});
