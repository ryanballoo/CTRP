// Test utilities for modal testing
import { render } from '@testing-library/react';
import React from 'react';

// Custom render function with providers if needed
export const renderWithProviders = (ui, options = {}) => {
  const Wrapper = ({ children }) => {
    return <div>{children}</div>;
  };

  return render(ui, { wrapper: Wrapper, ...options });
};

// Mock data generators
export const generateMockEmployeeData = (count = 3) => {
  const departments = ['IT', 'HR', 'Finance', 'Marketing', 'Sales'];
  const employees = [];

  for (let i = 1; i <= count; i++) {
    employees.push({
      id: i,
      name: `Employee ${i}`,
      department: departments[i % departments.length],
      email: `employee${i}@example.com`,
      risk_score: Math.floor(Math.random() * 100),
      training_progress: Math.floor(Math.random() * 100),
      last_training: new Date(2024, 0, i).toISOString(),
      status: ['Active', 'Completed', 'In Progress'][i % 3]
    });
  }

  return employees;
};

export const generateMockRiskData = (count = 3) => {
  const departments = ['IT', 'HR', 'Finance'];
  const employees = [];

  for (let i = 1; i <= count; i++) {
    employees.push({
      name: `User ${i}`,
      department: departments[i % departments.length],
      current_risk_score: Math.floor(Math.random() * 100),
      last_assessment: new Date(2024, 0, i).toISOString().split('T')[0]
    });
  }

  return { organization_risk_overview: employees };
};

// Test helpers
export const waitForLoadingToFinish = async (getByText) => {
  await waitFor(() => {
    expect(getByText('Loading...')).not.toBeInTheDocument();
  });
};

export const selectTrainingModule = (screen, moduleId) => {
  const select = screen.getByDisplayValue('Choose a training module...');
  fireEvent.change(select, { target: { value: moduleId } });
};

export const selectAssignmentType = (screen, type) => {
  const radio = screen.getByLabelText(new RegExp(type, 'i'));
  fireEvent.click(radio);
};

// Mock service responses
export const mockSuccessfulEmployeeService = (data) => ({
  getEmployeeList: jest.fn().mockResolvedValue(data)
});

export const mockFailedEmployeeService = (error = 'API Error') => ({
  getEmployeeList: jest.fn().mockRejectedValue(new Error(error))
});

export const mockSuccessfulRiskService = (data) => ({
  getOrganizationRiskOverview: jest.fn().mockResolvedValue(data),
  getDashboardData: jest.fn().mockResolvedValue({}),
  getMyRiskScore: jest.fn().mockResolvedValue({})
});

export const mockFailedRiskService = (error = 'API Error') => ({
  getOrganizationRiskOverview: jest.fn().mockRejectedValue(new Error(error)),
  getDashboardData: jest.fn().mockRejectedValue(new Error(error)),
  getMyRiskScore: jest.fn().mockRejectedValue(new Error(error))
});

// Chart testing helpers
export const expectChartToBeRendered = (screen, chartType) => {
  expect(screen.getByTestId(`${chartType}-chart`)).toBeInTheDocument();
  expect(screen.getByTestId('responsive-container')).toBeInTheDocument();
};

export const expectTableToContainData = (screen, data) => {
  data.forEach(item => {
    if (item.name) expect(screen.getByText(item.name)).toBeInTheDocument();
    if (item.department) expect(screen.getByText(item.department)).toBeInTheDocument();
  });
};

// Form testing helpers
export const fillTrainingAssignmentForm = (screen, { training, assignmentType, department, users }) => {
  if (training) {
    selectTrainingModule(screen, training);
  }
  
  if (assignmentType) {
    selectAssignmentType(screen, assignmentType);
  }
  
  if (department && assignmentType === 'department') {
    const deptSelect = screen.getByDisplayValue('Select department...');
    fireEvent.change(deptSelect, { target: { value: department } });
  }
  
  if (users && assignmentType === 'individual') {
    users.forEach(userId => {
      const checkbox = screen.getByLabelText(new RegExp(`User ${userId}`, 'i'));
      fireEvent.click(checkbox);
    });
  }
};

export const submitTrainingAssignment = (screen) => {
  const submitButton = screen.getByText('Assign Training');
  fireEvent.click(submitButton);
};