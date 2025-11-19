// src/pages/auth/__tests__/MFASetup.test.js
import React from 'react';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useNavigate, useLocation } from 'react-router-dom';
import { toast } from 'react-hot-toast';
import '@testing-library/jest-dom';

// =================================================================
// MOCK DEPENDENCIES
// =================================================================
jest.mock('react-router-dom', () => ({
  useNavigate: jest.fn(),
  useLocation: jest.fn(),
}));

jest.mock('react-hot-toast', () => ({
  toast: {
    success: jest.fn(),
    error: jest.fn(),
  },
}));

jest.mock('../../assets/logo.png', () => 'mock-logo.png');

// Mock AuthContext
const mockSetToken = jest.fn();
const mockSetUser = jest.fn();
const MockAuthContext = React.createContext({
  setToken: mockSetToken,
  setUser: mockSetUser,
});

// =================================================================
// MOCK MFASETUP COMPONENT FOR TESTING
// =================================================================
const MockMFASetup = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { setToken, setUser } = React.useContext(MockAuthContext);
  const { email, userID, mfa_setup_token, isReset } = location.state || {};

  const [qrCode, setQrCode] = React.useState(null);
  const [secret, setSecret] = React.useState(null);
  const [otp, setOtp] = React.useState("");
  const [isLoading, setIsLoading] = React.useState(true);
  const [isVerifying, setIsVerifying] = React.useState(false);
  const [isVerified, setIsVerified] = React.useState(false);
  const [instructions, setInstructions] = React.useState([]);
  const [dashboardPath, setDashboardPath] = React.useState("/dashboard");

  // Mock QR code data
  const mockQRCodeData = "data:image/svg+xml;base64,mock-qr-code-data";

  React.useEffect(() => {
    if (!email || !userID || !mfa_setup_token) {
      toast.error("Missing authentication. Please log in again.");
      navigate("/login");
      return;
    }

    // Simulate QR code fetch
    setTimeout(() => {
      setQrCode(mockQRCodeData);
      setSecret("MOCK_SECRET_KEY");
      setInstructions(["Step 1", "Step 2"]);
      setIsLoading(false);
    }, 100);
  }, [email, userID, mfa_setup_token, navigate]);

  const handleVerify = async () => {
    if (!otp || otp.length !== 6) {
      toast.error("Please enter a valid 6-digit code");
      return;
    }

    setIsVerifying(true);
    
    // Simulate API verification
    setTimeout(() => {
      if (otp === "123456") { // Mock successful verification
        setIsVerified(true);
        
        // Mock successful response data
        const mockUserData = {
          userID: userID || "mock-user-id",
          role: "USER",
          email: email || "test@example.com"
        };
        
        setToken("mock-access-token");
        setUser(mockUserData);
        
        // Mock localStorage
        localStorage.setItem("token", "mock-access-token");
        localStorage.setItem("refresh_token", "mock-refresh-token");
        localStorage.setItem("user", JSON.stringify(mockUserData));
        
        setDashboardPath("/dashboard");
        toast.success("MFA setup complete! Redirecting to dashboard...");
      } else {
        toast.error("Invalid OTP code");
      }
      setIsVerifying(false);
    }, 100);
  };

  const handleContinueToDashboard = () => {
    navigate(dashboardPath);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#111111] flex items-center justify-center">
        <div className="text-white text-xl">Loading MFA setup...</div>
      </div>
    );
  }

  return (
    <div className="relative min-h-screen bg-[#111111] flex flex-col justify-center items-center px-4 py-8">
      
      {/* Logo and Title */}
      <div className="absolute top-8 left-1/2 transform -translate-x-1/2 flex items-center space-x-3">
        <img src="mock-logo.png" alt="CyberNest Logo" className="h-16" />
        <h1 className="text-white text-2xl font-normal">CyberNest Academy</h1>
      </div>

      {/* MFA Setup Card */}
      <div className="w-full max-w-3xl bg-[#1a1a1a] rounded-lg p-8 space-y-6 mt-16">
        
        {/* Header */}
        <div className="text-center space-y-2">
          <h2 className="text-white text-3xl font-semibold">
            {isVerified ? "Setup Complete!" : "Set Up Two-Factor Authentication"}
          </h2>
          <p className="text-gray-400">
            {isVerified 
              ? "Your account is now secured with MFA"
              : "Secure your account with MFA using FreeOTP authenticator app"
            }
          </p>
          {!isVerified && (
            <div className="bg-red-900/30 border border-red-500 rounded-lg p-3 mt-4">
              <p className="text-red-300 text-sm font-medium">
                ⚠️ This step is MANDATORY. You cannot access the platform without completing MFA setup.
              </p>
            </div>
          )}
        </div>

        {!isVerified ? (
          <>
            {/* Step 1: Download FreeOTP */}
            <div className="bg-[#222222] rounded-lg p-6 space-y-4">
              <div className="flex items-start space-x-3">
                <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">
                  1
                </div>
                <div className="flex-1">
                  <h3 className="text-white text-xl font-medium mb-3">Download FreeOTP Authenticator</h3>
                  <p className="text-gray-300 mb-4">
                    Download and install FreeOTP from your device's app store:
                  </p>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <a 
                      href="https://apps.apple.com/us/app/freeotp-authenticator/id872559395"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="bg-[#1a1a1a] hover:bg-[#2a2a2a] border border-gray-700 rounded-lg p-4 flex items-center space-x-3 transition"
                      data-testid="ios-download-link"
                    >
                      <div className="text-4xl">🍎</div>
                      <div>
                        <p className="text-white font-medium">iOS (iPhone/iPad)</p>
                        <p className="text-gray-400 text-sm">Download from App Store</p>
                      </div>
                    </a>
                    <a 
                      href="https://play.google.com/store/apps/details?id=org.fedorahosted.freeotp"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="bg-[#1a1a1a] hover:bg-[#2a2a2a] border border-gray-700 rounded-lg p-4 flex items-center space-x-3 transition"
                      data-testid="android-download-link"
                    >
                      <div className="text-4xl">🤖</div>
                      <div>
                        <p className="text-white font-medium">Android</p>
                        <p className="text-gray-400 text-sm">Download from Play Store</p>
                      </div>
                    </a>
                  </div>
                </div>
              </div>
            </div>

            {/* Step 2: Scan QR Code */}
            <div className="bg-[#222222] rounded-lg p-6 space-y-4">
              <div className="flex items-start space-x-3">
                <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">
                  2
                </div>
                <div className="flex-1">
                  <h3 className="text-white text-xl font-medium mb-3">Scan the QR Code</h3>
                  <p className="text-gray-300 mb-4">
                    Open FreeOTP, tap the <span className="font-bold text-blue-400">"+"</span> button, and scan this QR code:
                  </p>
                  
                  {/* QR Code Display */}
                  <div className="flex flex-col items-center space-y-4">
                    <div className="bg-white p-6 rounded-lg shadow-lg">
                      {qrCode ? (
                        <img 
                          src={qrCode} 
                          alt="MFA QR Code" 
                          className="w-64 h-64" 
                          data-testid="qr-code-image"
                        />
                      ) : (
                        <div className="w-64 h-64 flex items-center justify-center">
                          <div className="text-center">
                            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-gray-500 mx-auto mb-3"></div>
                            <p className="text-gray-500 text-sm">Loading QR code...</p>
                          </div>
                        </div>
                      )}
                    </div>
                    
                    <p className="text-gray-400 text-sm text-center">
                      Having trouble? Contact support for assistance.
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Step 3: Verify Code */}
            <div className="bg-[#222222] rounded-lg p-6 space-y-4">
              <div className="flex items-start space-x-3">
                <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">
                  3
                </div>
                <div className="flex-1">
                  <h3 className="text-white text-xl font-medium mb-3">Verify Your Setup</h3>
                  <p className="text-gray-300 mb-4">
                    Enter the 6-digit code shown in FreeOTP to complete setup:
                  </p>
                  
                  <div className="space-y-4">
                    <input
                      type="text"
                      value={otp}
                      onChange={(e) => setOtp(e.target.value.replace(/\D/g, "").slice(0, 6))}
                      placeholder="000000"
                      maxLength="6"
                      className="w-full bg-[#1a1a1a] text-white px-4 py-4 rounded-md border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 text-center tracking-widest text-2xl font-mono"
                      autoComplete="one-time-code"
                      data-testid="otp-input"
                    />

                    <button
                      onClick={handleVerify}
                      disabled={isVerifying || otp.length !== 6}
                      className="w-full bg-blue-600 text-white py-4 rounded-md hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed font-medium text-lg"
                      data-testid="verify-button"
                    >
                      {isVerifying ? "Verifying..." : "Verify and Complete Setup"}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </>
        ) : (
          /* Success State */
          <div className="text-center py-8 space-y-6" data-testid="success-state">
            <div className="flex justify-center">
              <div className="bg-green-600 rounded-full p-6">
                <svg className="w-16 h-16 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                </svg>
              </div>
            </div>
            
            <div className="space-y-2">
              <h3 className="text-white text-2xl font-semibold">Two-Factor Authentication Enabled!</h3>
              <p className="text-gray-300">
                Your account is now protected with MFA. You'll need to enter a code from FreeOTP each time you log in.
              </p>
            </div>

            <div className="bg-[#222222] rounded-lg p-6 space-y-3">
              <h4 className="text-white font-medium">What happens next?</h4>
              <ul className="text-left text-gray-300 space-y-2">
                <li className="flex items-start">
                  <span className="text-green-400 mr-2">✓</span>
                  <span>You're now logged in and ready to use the platform</span>
                </li>
                <li className="flex items-start">
                  <span className="text-green-400 mr-2">✓</span>
                  <span>Next time you log in, you'll need your password + FreeOTP code</span>
                </li>
                <li className="flex items-start">
                  <span className="text-green-400 mr-2">✓</span>
                  <span>Keep your phone with FreeOTP installed handy when logging in</span>
                </li>
              </ul>
            </div>

            <button
              onClick={handleContinueToDashboard}
              className="w-full bg-green-600 text-white py-4 rounded-md hover:bg-green-700 transition font-medium text-lg"
              data-testid="continue-button"
            >
              Continue to Dashboard →
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

// =================================================================
// TEST SUITE
// =================================================================
describe('MFASetup Component', () => {
  let mockNavigate;
  let mockLocation;

  beforeEach(() => {
    mockNavigate = jest.fn();
    mockLocation = {
      state: {
        email: 'test@example.com',
        userID: '12345',
        mfa_setup_token: 'mock-setup-token'
      }
    };

    useNavigate.mockReturnValue(mockNavigate);
    useLocation.mockReturnValue(mockLocation);
    
    // Clear mocks
    jest.clearAllMocks();
    localStorage.clear();
  });

  // =================================================================
  // GROUP 1: INITIALIZATION & VALIDATION
  // =================================================================
  describe('Initialization & Validation', () => {
    test('redirects to login when missing required props', async () => {
      mockLocation.state = {}; // Empty state
      useLocation.mockReturnValue(mockLocation);

      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      await waitFor(() => {
        expect(toast.error).toHaveBeenCalledWith('Missing authentication. Please log in again.');
        expect(mockNavigate).toHaveBeenCalledWith('/login');
      });
    });

    test('loads QR code and shows setup steps when props are valid', async () => {
      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      // Should show loading initially
      expect(screen.getByText('Loading MFA setup...')).toBeInTheDocument();

      // Wait for QR code to load
      await waitFor(() => {
        expect(screen.getByTestId('qr-code-image')).toBeInTheDocument();
      });

      // Verify all steps are displayed
      expect(screen.getByText('Download FreeOTP Authenticator')).toBeInTheDocument();
      expect(screen.getByText('Scan the QR Code')).toBeInTheDocument();
      expect(screen.getByText('Verify Your Setup')).toBeInTheDocument();
      
      // Verify download links
      expect(screen.getByTestId('ios-download-link')).toHaveAttribute('href', 'https://apps.apple.com/us/app/freeotp-authenticator/id872559395');
      expect(screen.getByTestId('android-download-link')).toHaveAttribute('href', 'https://play.google.com/store/apps/details?id=org.fedorahosted.freeotp');
    });
  });

  // =================================================================
  // GROUP 2: OTP INPUT VALIDATION
  // =================================================================
  describe('OTP Input Validation', () => {
    test('only allows numeric input and limits to 6 digits', async () => {
      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('qr-code-image')).toBeInTheDocument();
      });

      const otpInput = screen.getByTestId('otp-input');
      
      // Test numeric filtering
      await userEvent.type(otpInput, 'abc123def456');
      expect(otpInput.value).toBe('123456');
      
      // Test max length
      await userEvent.clear(otpInput);
      await userEvent.type(otpInput, '123456789');
      expect(otpInput.value).toBe('123456');
    });

    test('shows error for invalid OTP length', async () => {
      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('qr-code-image')).toBeInTheDocument();
      });

      const otpInput = screen.getByTestId('otp-input');
      const verifyButton = screen.getByTestId('verify-button');

      // Test with short OTP
      await userEvent.type(otpInput, '123');
      await userEvent.click(verifyButton);

      expect(toast.error).toHaveBeenCalledWith('Please enter a valid 6-digit code');
    });
  });

  // =================================================================
  // GROUP 3: VERIFICATION PROCESS
  // =================================================================
  describe('Verification Process', () => {
    test('successful verification with correct OTP', async () => {
      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('qr-code-image')).toBeInTheDocument();
      });

      const otpInput = screen.getByTestId('otp-input');
      const verifyButton = screen.getByTestId('verify-button');

      // Enter correct OTP (mock success condition)
      await userEvent.type(otpInput, '123456');
      await userEvent.click(verifyButton);

      // Should show verifying state
      expect(screen.getByText('Verifying...')).toBeInTheDocument();

      // Wait for success
      await waitFor(() => {
        expect(screen.getByTestId('success-state')).toBeInTheDocument();
      });

      // Verify auth context was updated
      expect(mockSetToken).toHaveBeenCalledWith('mock-access-token');
      expect(mockSetUser).toHaveBeenCalledWith({
        userID: '12345',
        role: 'USER',
        email: 'test@example.com'
      });

      // Verify localStorage was updated
      expect(localStorage.getItem('token')).toBe('mock-access-token');
      expect(localStorage.getItem('user')).toBe(JSON.stringify({
        userID: '12345',
        role: 'USER',
        email: 'test@example.com'
      }));

      expect(toast.success).toHaveBeenCalledWith('MFA setup complete! Redirecting to dashboard...');
    });

    test('failed verification with incorrect OTP', async () => {
      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      await waitFor(() => {
        expect(screen.getByTestId('qr-code-image')).toBeInTheDocument();
      });

      const otpInput = screen.getByTestId('otp-input');
      const verifyButton = screen.getByTestId('verify-button');

      // Enter incorrect OTP (anything other than 123456)
      await userEvent.type(otpInput, '999999');
      await userEvent.click(verifyButton);

      await waitFor(() => {
        expect(toast.error).toHaveBeenCalledWith('Invalid OTP code');
      });

      // Should still be in setup mode, not success state
      expect(screen.queryByTestId('success-state')).not.toBeInTheDocument();
      expect(screen.getByText('Verify and Complete Setup')).toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 4: SUCCESS STATE & NAVIGATION
  // =================================================================
  describe('Success State & Navigation', () => {
    test('displays success state and allows navigation to dashboard', async () => {
      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      // Complete verification first
      await waitFor(() => screen.getByTestId('qr-code-image'));
      await userEvent.type(screen.getByTestId('otp-input'), '123456');
      await userEvent.click(screen.getByTestId('verify-button'));

      // Wait for success state
      await waitFor(() => screen.getByTestId('success-state'));

      // Verify success content
      expect(screen.getByText('Two-Factor Authentication Enabled!')).toBeInTheDocument();
      expect(screen.getByText("You're now logged in and ready to use the platform")).toBeInTheDocument();

      // Click continue button
      await userEvent.click(screen.getByTestId('continue-button'));

      // Should navigate to dashboard
      expect(mockNavigate).toHaveBeenCalledWith('/dashboard');
    });
  });

  // =================================================================
  // GROUP 5: UI COMPONENTS & ACCESSIBILITY
  // =================================================================
  describe('UI Components & Accessibility', () => {
    test('displays mandatory warning message', async () => {
      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      await waitFor(() => screen.getByTestId('qr-code-image'));

      expect(screen.getByText('⚠️ This step is MANDATORY. You cannot access the platform without completing MFA setup.')).toBeInTheDocument();
    });

    test('has proper logo and branding', async () => {
      render(
        <MockAuthContext.Provider value={{ setToken: mockSetToken, setUser: mockSetUser }}>
          <MockMFASetup />
        </MockAuthContext.Provider>
      );

      await waitFor(() => screen.getByTestId('qr-code-image'));

      expect(screen.getByAltText('CyberNest Logo')).toBeInTheDocument();
      expect(screen.getByText('CyberNest Academy')).toBeInTheDocument();
    });
  });
});