import '@testing-library/jest-dom';

// Mock window.alert for testing
global.alert = jest.fn();

// Mock console.log for cleaner test output during testing
global.console = {
  ...console,
  log: jest.fn(),
  warn: jest.fn(),
  error: jest.fn(),
};