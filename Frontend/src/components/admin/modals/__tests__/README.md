# Modal Testing Guide

## Overview
Comprehensive unit tests for RiskAnalysisModal and UserProgressModal components.

## Test Structure

### RiskAnalysisModal Tests
- **Modal Rendering**: Open/close states
- **Data Loading**: API calls, loading states, error handling
- **Tab Navigation**: All 4 tabs (High Risk, Departments, Trends, Recommendations)
- **High Risk Users**: User display, risk alerts, empty states
- **Trends**: Period selectors, chart rendering, metrics
- **Department Analysis**: Charts, tables, calculations
- **Edge Cases**: Empty data, missing fields
- **Accessibility**: ARIA labels, keyboard navigation

### UserProgressModal Tests
- **Modal Rendering**: Open/close states
- **Data Loading**: Employee service integration
- **Tab Navigation**: All 5 tabs (Overview, Users, Departments, Trends, Assign)
- **Overview**: Metrics, charts, activity
- **Users**: List display, risk scores, progress
- **Department View**: Charts, statistics
- **Training Assignment**: All assignment types, validation, search
- **Risk Integration**: Color coding, thresholds
- **Edge Cases**: Empty data, missing fields
- **Accessibility**: ARIA labels, keyboard navigation

## Running Tests

```bash
# Run all modal tests
npm run test:modals

# Run with coverage
npm run test:coverage

# Watch mode
npm run test:watch

# Run specific test file
npm test RiskAnalysisModal.test.jsx
npm test UserProgressModal.test.jsx
```

## Test Coverage Goals
- **Branches**: 80%+
- **Functions**: 80%+
- **Lines**: 80%+
- **Statements**: 80%+

## Key Testing Patterns

### Mocking Services
```javascript
jest.mock('../../../../services/riskService');
riskService.getOrganizationRiskOverview.mockResolvedValue(mockData);
```

### Testing Async Operations
```javascript
await waitFor(() => {
  expect(screen.getByText('Expected Text')).toBeInTheDocument();
});
```

### Testing User Interactions
```javascript
fireEvent.click(screen.getByText('Button Text'));
fireEvent.change(input, { target: { value: 'new value' } });
```

### Testing Charts
```javascript
expect(screen.getByTestId('bar-chart')).toBeInTheDocument();
expect(screen.getByTestId('responsive-container')).toBeInTheDocument();
```

## Mock Data
- `mockRiskData`: Organization risk overview
- `mockEmployeeData`: Employee list with progress
- `mockTrainingModules`: Available training modules

## Utilities
- `testUtils.js`: Helper functions for common operations
- `setup.js`: Global test setup and mocks
- Mock generators for consistent test data

## Best Practices
1. Test user workflows, not implementation details
2. Use realistic mock data
3. Test error states and edge cases
4. Verify accessibility features
5. Test all interactive elements
6. Mock external dependencies
7. Use descriptive test names
8. Group related tests with describe blocks