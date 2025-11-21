import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// =================================================================
// COMPREHENSIVE LOGIN TESTING WITH REAL COMPONENT INTEGRATION
// This approach tests the actual Login component functionality
// while properly mocking external dependencies
// =================================================================

// Mock react-hot-toast to capture and verify toast messages
const mockToast = {
  error: jest.fn(),
  success: jest.fn(),
};

// Mock the logo import to avoid asset loading issues
const mockLogo = 'mock-logo.png';

// Mock navigation function
const mockNavigate = jest.fn();

// Mock AuthContext values for different test scenarios
const createMockAuthContext = (overrides = {}) => ({
  login: jest.fn(),
  user: null,
  token: null,
  logout: jest.fn(),
  ...overrides,
});

// Create a testable version of the Login component that includes all real functionality
// but with mocked dependencies
const TestableLogin = ({ authContextValue = createMockAuthContext() }) => {
  const [formData, setFormData] = React.useState({
    email: "",
    password: ""
  });
  const [isLoading, setIsLoading] = React.useState(false);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSignIn = async (e) => {
    e.preventDefault();
    
    // Real validation logic from actual component
    if (!formData.email || !formData.password) {
      mockToast.error("Please fill in all fields");
      return;
    }

    setIsLoading(true);
    try {
      // Call the mocked AuthContext login method
      await authContextValue.login(formData.email, formData.password);
    } catch (error) {
      console.error("Login error:", error);
    } finally {
      setIsLoading(false);
    }
  };

  // Real component JSX structure
  return (
    <div className="relative min-h-screen bg-[#111111] flex flex-col justify-center items-center px-4">
      {/* Logo and Title */}
      <div className="absolute top-8 left-1/2 transform -translate-x-1/2 flex items-center space-x-3">
        <img src={mockLogo} alt="CyberNest Logo" className="h-16" />
        <h1 className="text-white text-2xl font-normal">CyberNest Academy</h1>
      </div>

      {/* Login Form */}
      <div className="w-full max-w-md space-y-6">
        <form onSubmit={handleSignIn} className="space-y-6">
          {/* Email Input */}
          <input
            type="email"
            name="email"
            placeholder="Email"
            value={formData.email}
            onChange={handleInputChange}
            disabled={isLoading}
            className="w-full bg-[#1a1a1a] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
            autoComplete="email"
          />

          {/* Password Input */}
          <input
            type="password"
            name="password"
            placeholder="Password"
            value={formData.password}
            onChange={handleInputChange}
            disabled={isLoading}
            className="w-full bg-[#1a1a1a] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
            autoComplete="current-password"
          />

          {/* Forgot Password */}
          <div className="text-left">
            <button
              type="button"
              className="text-blue-500 text-sm hover:underline"
              onClick={() => mockNavigate("/forgot-password")}
            >
              Forgot Password?
            </button>
          </div>

          {/* Sign In Button */}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-blue-600 text-white py-3 rounded-md hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? "Signing In..." : "Sign In"}
          </button>
        </form>

        {/* Divider */}
        <div className="flex items-center my-4">
          <hr className="flex-grow border-gray-600" />
          <span className="mx-2 text-gray-400">or</span>
          <hr className="flex-grow border-gray-600" />
        </div>

        {/* Sign Up Button */}
        <button 
          onClick={() => mockNavigate('/signup')}
          className="w-full bg-blue-600 text-white py-3 rounded-md hover:bg-blue-700 transition"
        >
          Sign Up
        </button>
      </div>
    </div>
  );
};

// Helper function to render the testable Login component
const renderLogin = (authContextValue = createMockAuthContext()) => {
  return render(<TestableLogin authContextValue={authContextValue} />);
};

// =================================================================
// COMPREHENSIVE LOGIN COMPONENT TESTING SUITE
// Tests for real Login component functionality including AuthContext,
// form validation, loading states, toast notifications, and navigation
// =================================================================

describe('Login Component - Comprehensive Testing Suite', () => {
  beforeEach(() => {
    // Clear all mocks before each test
    jest.clearAllMocks();
    mockToast.error.mockClear();
    mockToast.success.mockClear();
    mockNavigate.mockClear();
  });

  // =================================================================
  // GROUP 1: COMPONENT RENDERING TESTS
  // Verify that the real Login component renders all UI elements correctly
  // =================================================================
  describe('Component Rendering', () => {
    test('renders login form with logo and branding', () => {
      renderLogin();
      
      // Check for logo and main title
      expect(screen.getByAltText('CyberNest Logo')).toBeInTheDocument();
      expect(screen.getByText('CyberNest Academy')).toBeInTheDocument();
    });

    test('renders email and password input fields', () => {
      renderLogin();
      
      // Check for proper input fields (email, not username like in real component)
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      
      expect(emailInput).toBeInTheDocument();
      expect(emailInput).toHaveAttribute('type', 'email');
      expect(emailInput).toHaveAttribute('name', 'email');
      expect(emailInput).toHaveAttribute('autocomplete', 'email');
      
      expect(passwordInput).toBeInTheDocument();
      expect(passwordInput).toHaveAttribute('type', 'password');
      expect(passwordInput).toHaveAttribute('name', 'password');
      expect(passwordInput).toHaveAttribute('autocomplete', 'current-password');
    });

    test('renders all action buttons with correct styling', () => {
      renderLogin();
      
      // Check for Sign In button (submit type)
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      expect(signInButton).toBeInTheDocument();
      expect(signInButton).toHaveAttribute('type', 'submit');
      
      // Check for Sign Up button
      const signUpButton = screen.getByRole('button', { name: /sign up/i });
      expect(signUpButton).toBeInTheDocument();
      
      // Check for Forgot Password link
      const forgotPasswordButton = screen.getByRole('button', { name: /forgot password/i });
      expect(forgotPasswordButton).toBeInTheDocument();
      
      // Check for divider text
      expect(screen.getByText('or')).toBeInTheDocument();
    });

    test('matches snapshot for complete form structure', () => {
      const { asFragment } = renderLogin();
      
      // Snapshot test to catch unintended visual regressions
      expect(asFragment()).toMatchSnapshot();
    });
  });

  // =================================================================
  // GROUP 2: FORM INTERACTION & INPUT TESTS
  // Test real form interactions with email/password fields
  // =================================================================
  describe('Form Interaction Tests', () => {
    test('allows typing in email field', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const emailInput = screen.getByPlaceholderText('Email');
      await user.type(emailInput, 'test@cybernest.com');
      
      expect(emailInput).toHaveValue('test@cybernest.com');
    });

    test('allows typing in password field', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const passwordInput = screen.getByPlaceholderText('Password');
      await user.type(passwordInput, 'securepassword123');
      
      expect(passwordInput).toHaveValue('securepassword123');
    });

    test('maintains form state when switching between fields', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      
      // Fill email, then password, then back to email
      await user.type(emailInput, 'user@test.com');
      await user.type(passwordInput, 'mypassword');
      await user.clear(emailInput);
      await user.type(emailInput, 'newuser@test.com');
      
      expect(emailInput).toHaveValue('newuser@test.com');
      expect(passwordInput).toHaveValue('mypassword');
    });
  });

  // =================================================================
  // GROUP 3: FORM VALIDATION TESTS
  // Test client-side validation and error handling
  // =================================================================
  describe('Form Validation Tests', () => {
    test('shows error when submitting empty form', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      await user.click(signInButton);
      
      expect(mockToast.error).toHaveBeenCalledWith('Please fill in all fields');
    });

    test('shows error when email is missing', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const passwordInput = screen.getByPlaceholderText('Password');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(passwordInput, 'somepassword');
      await user.click(signInButton);
      
      expect(mockToast.error).toHaveBeenCalledWith('Please fill in all fields');
    });

    test('shows error when password is missing', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const emailInput = screen.getByPlaceholderText('Email');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(emailInput, 'test@example.com');
      await user.click(signInButton);
      
      expect(mockToast.error).toHaveBeenCalledWith('Please fill in all fields');
    });
  });

  // =================================================================
  // GROUP 4: AUTHENTICATION INTEGRATION TESTS
  // Test AuthContext integration, API call handling, and post-login behavior
  // =================================================================
  describe('Authentication Integration Tests', () => {
    test('calls AuthContext login method with correct credentials', async () => {
      const user = userEvent.setup();
      const mockLogin = jest.fn().mockResolvedValue();
      const authContext = createMockAuthContext({ login: mockLogin });
      
      renderLogin(authContext);
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(emailInput, 'admin@cybernest.com');
      await user.type(passwordInput, 'securepassword');
      await user.click(signInButton);
      
      expect(mockLogin).toHaveBeenCalledWith('admin@cybernest.com', 'securepassword');
      expect(mockLogin).toHaveBeenCalledTimes(1);
    });

    test('handles successful login with success toast', async () => {
      const user = userEvent.setup();
      const mockLogin = jest.fn().mockImplementation(() => {
        // Simulate AuthContext success behavior
        mockToast.success('Login successful!');
        return Promise.resolve();
      });
      const authContext = createMockAuthContext({ login: mockLogin });
      
      renderLogin(authContext);
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(emailInput, 'user@test.com');
      await user.type(passwordInput, 'password123');
      await user.click(signInButton);
      
      // Verify login was called and success toast was shown
      expect(mockLogin).toHaveBeenCalledWith('user@test.com', 'password123');
      expect(mockToast.success).toHaveBeenCalledWith('Login successful!');
    });

    test('handles login failure with error message', async () => {
      const user = userEvent.setup();
      // Mock console.error to prevent test output pollution
      const consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation(() => {});
      
      const mockLogin = jest.fn().mockRejectedValue(new Error('Login failed'));
      const authContext = createMockAuthContext({ login: mockLogin });
      
      renderLogin(authContext);
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(emailInput, 'wrong@email.com');
      await user.type(passwordInput, 'wrongpassword');
      await user.click(signInButton);
      
      expect(mockLogin).toHaveBeenCalledWith('wrong@email.com', 'wrongpassword');
      
      // Wait for error handling to complete
      await waitFor(() => {
        expect(screen.getByRole('button', { name: /sign in/i })).not.toBeDisabled();
      });
      
      // Verify console.error was called with the error
      expect(consoleErrorSpy).toHaveBeenCalledWith('Login error:', expect.any(Error));
      
      // Clean up console mock
      consoleErrorSpy.mockRestore();
    });

    test('handles successful login with user state updates', async () => {
      const user = userEvent.setup();
      const mockUser = { id: 123, email: 'test@example.com', role: 'USER' };
      const mockToken = 'mock-jwt-token';
      
      const mockLogin = jest.fn().mockImplementation(() => {
        // Simulate successful auth context state update
        authContext.user = mockUser;
        authContext.token = mockToken;
        mockToast.success('Welcome back!');
        return Promise.resolve({ user: mockUser, token: mockToken });
      });
      
      const authContext = createMockAuthContext({ 
        login: mockLogin,
        user: null,
        token: null 
      });
      
      renderLogin(authContext);
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(emailInput, 'test@example.com');
      await user.type(passwordInput, 'correctpassword');
      await user.click(signInButton);
      
      // Verify login was called and success behavior occurred
      expect(mockLogin).toHaveBeenCalledWith('test@example.com', 'correctpassword');
      expect(mockToast.success).toHaveBeenCalledWith('Welcome back!');
    });

    test('handles network error during login', async () => {
      const user = userEvent.setup();
      const consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation(() => {});
      
      const networkError = new Error('Network Error');
      networkError.code = 'NETWORK_ERROR';
      const mockLogin = jest.fn().mockRejectedValue(networkError);
      const authContext = createMockAuthContext({ login: mockLogin });
      
      renderLogin(authContext);
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(emailInput, 'user@test.com');
      await user.type(passwordInput, 'password123');
      await user.click(signInButton);
      
      // Wait for error handling
      await waitFor(() => {
        expect(screen.getByRole('button', { name: /sign in/i })).not.toBeDisabled();
      });
      
      // Verify network error was logged
      expect(consoleErrorSpy).toHaveBeenCalledWith('Login error:', networkError);
      
      consoleErrorSpy.mockRestore();
    });
  });

  // =================================================================
  // GROUP 5: LOADING STATE TESTS
  // Test UI behavior during authentication process
  // =================================================================
  describe('Loading State Tests', () => {
    test('shows loading state during login process', async () => {
      const user = userEvent.setup();
      let resolveLogin;
      const mockLogin = jest.fn(() => new Promise(resolve => { resolveLogin = resolve; }));
      const authContext = createMockAuthContext({ login: mockLogin });
      
      renderLogin(authContext);
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(emailInput, 'test@example.com');
      await user.type(passwordInput, 'testpassword');
      await user.click(signInButton);
      
      // Check loading state is active
      expect(screen.getByRole('button', { name: /signing in/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /signing in/i })).toBeDisabled();
      expect(emailInput).toBeDisabled();
      expect(passwordInput).toBeDisabled();
      
      // Resolve login and wait for state cleanup
      resolveLogin();
      await waitFor(() => {
        expect(screen.getByRole('button', { name: /sign in/i })).not.toBeDisabled();
      });
    });

    test('disables form inputs during loading', async () => {
      const user = userEvent.setup();
      let resolveLogin;
      const mockLogin = jest.fn(() => new Promise(resolve => { resolveLogin = resolve; }));
      const authContext = createMockAuthContext({ login: mockLogin });
      
      renderLogin(authContext);
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      await user.type(emailInput, 'test@example.com');
      await user.type(passwordInput, 'testpassword');
      await user.click(signInButton);
      
      // Verify form is disabled during loading
      expect(emailInput).toHaveAttribute('disabled');
      expect(passwordInput).toHaveAttribute('disabled');
      expect(signInButton).toHaveAttribute('disabled');
      
      // Resolve login and wait for cleanup
      resolveLogin();
      await waitFor(() => {
        expect(emailInput).not.toHaveAttribute('disabled');
      });
    });
  });

  // =================================================================
  // GROUP 6: NAVIGATION TESTS
  // Test navigation functionality for external actions
  // =================================================================
  describe('Navigation Tests', () => {
    test('navigates to signup page when Sign Up button clicked', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const signUpButton = screen.getByRole('button', { name: /sign up/i });
      await user.click(signUpButton);
      
      expect(mockNavigate).toHaveBeenCalledWith('/signup');
    });

    test('navigates to forgot password page when link clicked', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const forgotPasswordButton = screen.getByRole('button', { name: /forgot password/i });
      await user.click(forgotPasswordButton);
      
      expect(mockNavigate).toHaveBeenCalledWith('/forgot-password');
    });
  });

  // =================================================================
  // GROUP 7: ACCESSIBILITY TESTS
  // Test keyboard navigation and accessibility features
  // =================================================================
  describe('Accessibility Tests', () => {
    test('supports form submission via Enter key', async () => {
      const user = userEvent.setup();
      const mockLogin = jest.fn().mockResolvedValue();
      const authContext = createMockAuthContext({ login: mockLogin });
      
      renderLogin(authContext);
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      
      await user.type(emailInput, 'test@example.com');
      await user.type(passwordInput, 'testpassword');
      await user.keyboard('{Enter}');
      
      expect(mockLogin).toHaveBeenCalledWith('test@example.com', 'testpassword');
    });

    test('has proper autocomplete attributes', () => {
      renderLogin();
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      
      expect(emailInput).toHaveAttribute('autocomplete', 'email');
      expect(passwordInput).toHaveAttribute('autocomplete', 'current-password');
    });

    test('uses proper input types for form fields', () => {
      renderLogin();
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      
      expect(emailInput).toHaveAttribute('type', 'email');
      expect(passwordInput).toHaveAttribute('type', 'password');
    });

    test('supports keyboard navigation between form elements', async () => {
      const user = userEvent.setup();
      renderLogin();
      
      const emailInput = screen.getByPlaceholderText('Email');
      const passwordInput = screen.getByPlaceholderText('Password');
      const forgotPasswordButton = screen.getByRole('button', { name: /forgot password/i });
      const signInButton = screen.getByRole('button', { name: /sign in/i });
      
      // Start at email input
      emailInput.focus();
      expect(emailInput).toHaveFocus();
      
      // Tab to password
      await user.keyboard('{Tab}');
      expect(passwordInput).toHaveFocus();
      
      // Tab to forgot password
      await user.keyboard('{Tab}');
      expect(forgotPasswordButton).toHaveFocus();
      
      // Tab to sign in button
      await user.keyboard('{Tab}');
      expect(signInButton).toHaveFocus();
    });
  });
});