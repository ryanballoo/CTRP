import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import UserProgressModal from '../UserProgressModal';
import { riskService } from '../../../../services/riskService';

// Mock services
jest.mock('../../../../services/riskService', () => ({
  riskService: {
    getOrganizationRiskOverview: jest.fn()
  }
}));

jest.mock('../../../../services/trainingModules', () => ({
  getModules: jest.fn(() => [
    { id: 1, title: 'Cybersecurity Basics' },
    { id: 2, title: 'Phishing Awareness' }
  ])
}));

// Mock recharts
jest.mock('recharts', () => ({
  BarChart: ({ children }) => <div data-testid="bar-chart">{children}</div>,
  LineChart: ({ children }) => <div data-testid="line-chart">{children}</div>,
  PieChart: ({ children }) => <div data-testid="pie-chart">{children}</div>,
  Bar: () => <div data-testid="bar" />,
  Line: () => <div data-testid="line" />,
  Pie: () => <div data-testid="pie" />,
  Cell: () => <div data-testid="cell" />,
  XAxis: () => <div data-testid="x-axis" />,
  YAxis: () => <div data-testid="y-axis" />,
  CartesianGrid: () => <div data-testid="cartesian-grid" />,
  Tooltip: () => <div data-testid="tooltip" />,
  Legend: () => <div data-testid="legend" />,
  ResponsiveContainer: ({ children }) => <div data-testid="responsive-container">{children}</div>
}));

const mockRiskData = {
  organization_risk_overview: [
    {
      name: 'John Doe',
      department: 'IT',
      current_risk_score: 75,
      last_assessment: '2024-01-15',
      role: 'EMPLOYEE'
    },
    {
      name: 'Jane Smith',
      department: 'HR',
      current_risk_score: 45,
      last_assessment: '2024-01-10',
      role: 'EMPLOYEE'
    },
    {
      name: 'Bob Wilson',
      department: 'Finance',
      current_risk_score: 30,
      last_assessment: '2024-01-12',
      role: 'EMPLOYEE'
    }
  ]
};

describe('UserProgressModal', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    riskService.getOrganizationRiskOverview.mockResolvedValue(mockRiskData);
  });

  describe('Modal Rendering', () => {
    test('renders modal when open', () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      expect(screen.getByText('Training Performance Analytics')).toBeInTheDocument();
    });

    test('does not render when closed', () => {
      render(<UserProgressModal isOpen={false} onClose={jest.fn()} />);
      expect(screen.queryByText('Training Performance Analytics')).not.toBeInTheDocument();
    });
  });

  describe('Data Loading', () => {
    test('loads risk data on mount', async () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);

      await waitFor(() => {
        expect(riskService.getOrganizationRiskOverview).toHaveBeenCalled();
      });
    });

    test('handles loading error gracefully', async () => {
      riskService.getOrganizationRiskOverview.mockRejectedValue(new Error('API Error'));
      
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);

      // Component should still render even with API error
      expect(screen.getByText('Training Performance Analytics')).toBeInTheDocument();
    });
  });

  describe('Tab Navigation', () => {
    beforeEach(async () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => expect(riskService.getOrganizationRiskOverview).toHaveBeenCalled());
    });

    test('switches to users tab', () => {
      fireEvent.click(screen.getByText('User Details'));
      expect(screen.getByText('User')).toBeInTheDocument();
    });

    test('switches to departments tab', () => {
      fireEvent.click(screen.getByText('Departments'));
      expect(screen.getByTestId('bar-chart')).toBeInTheDocument();
    });

    test('switches to trends tab', () => {
      fireEvent.click(screen.getByText('Trends'));
      expect(screen.getByTestId('line-chart')).toBeInTheDocument();
    });

    test('switches to assign training tab', () => {
      fireEvent.click(screen.getByText('Assign Training'));
      expect(screen.getByText('Select Training Module')).toBeInTheDocument();
    });
  });

  describe('Overview Tab', () => {
    beforeEach(async () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => expect(riskService.getOrganizationRiskOverview).toHaveBeenCalled());
    });

    test('displays user metrics', () => {
      expect(screen.getByText('Total Users')).toBeInTheDocument();
      expect(screen.getByText('Avg Progress')).toBeInTheDocument();
    });

    test('shows risk distribution', () => {
      expect(screen.getByText('Risk Distribution')).toBeInTheDocument();
      expect(screen.getByTestId('pie-chart')).toBeInTheDocument();
    });
  });

  describe('Users Tab', () => {
    beforeEach(async () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => expect(riskService.getOrganizationRiskOverview).toHaveBeenCalled());
      fireEvent.click(screen.getByText('User Details'));
    });

    test('displays user list with details', async () => {
      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
        expect(screen.getByText('IT')).toBeInTheDocument();
        expect(screen.getByText('Finance')).toBeInTheDocument();
      });
    });

    test('shows risk scores with color coding', async () => {
      await waitFor(() => {
        expect(screen.getByText('75/100')).toBeInTheDocument();
        expect(screen.getByText('45/100')).toBeInTheDocument();
        expect(screen.getByText('30/100')).toBeInTheDocument();
      });
    });
  });

  describe('Department Tab', () => {
    beforeEach(async () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => expect(riskService.getOrganizationRiskOverview).toHaveBeenCalled());
      fireEvent.click(screen.getByText('Departments'));
    });

    test('displays department chart', () => {
      expect(screen.getByTestId('bar-chart')).toBeInTheDocument();
    });

    test('shows department statistics', async () => {
      await waitFor(() => {
        expect(screen.getByText('Department Summary')).toBeInTheDocument();
      });
    });
  });

  describe('Assign Training Tab', () => {
    beforeEach(async () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => expect(riskService.getOrganizationRiskOverview).toHaveBeenCalled());
      fireEvent.click(screen.getByText('Assign Training'));
    });

    test('displays training module selection', () => {
      expect(screen.getByText('Select Training Module')).toBeInTheDocument();
      expect(screen.getByText('Cybersecurity Basics')).toBeInTheDocument();
      expect(screen.getByText('Phishing Awareness')).toBeInTheDocument();
    });

    test('shows assignment target options', () => {
      expect(screen.getByText('All Users')).toBeInTheDocument();
      expect(screen.getByText('Specific Department')).toBeInTheDocument();
      expect(screen.getByText('Individual Users')).toBeInTheDocument();
    });

    test('handles all users assignment', () => {
      const trainingSelect = screen.getByDisplayValue('Choose a training module...');
      fireEvent.change(trainingSelect, { target: { value: '1' } });

      const assignButton = screen.getByText('Assign Training');
      fireEvent.click(assignButton);

      expect(global.alert).toHaveBeenCalledWith(
        expect.stringContaining('Cybersecurity Basics')
      );
    });

    test('handles department assignment', () => {
      const trainingSelect = screen.getByDisplayValue('Choose a training module...');
      fireEvent.change(trainingSelect, { target: { value: '1' } });

      const deptRadio = screen.getByLabelText('Specific Department');
      fireEvent.click(deptRadio);

      const deptSelect = screen.getByDisplayValue('Select department...');
      fireEvent.change(deptSelect, { target: { value: 'IT' } });

      const assignButton = screen.getByText('Assign Training');
      fireEvent.click(assignButton);

      expect(global.alert).toHaveBeenCalledWith(
        expect.stringContaining('IT department')
      );
    });

    test('handles individual user assignment', async () => {
      const trainingSelect = screen.getByDisplayValue('Choose a training module...');
      fireEvent.change(trainingSelect, { target: { value: '1' } });

      const individualRadio = screen.getByLabelText('Individual Users');
      fireEvent.click(individualRadio);

      await waitFor(() => {
        const userCheckbox = screen.getByLabelText(/John Doe/);
        fireEvent.click(userCheckbox);
      });

      const assignButton = screen.getByText('Assign Training');
      fireEvent.click(assignButton);

      expect(global.alert).toHaveBeenCalledWith(
        expect.stringContaining('1 selected users')
      );
    });

    test('validates training selection', () => {
      const assignButton = screen.getByText('Assign Training');
      fireEvent.click(assignButton);

      expect(global.alert).toHaveBeenCalledWith('Please select a training module');
    });

    test('user search functionality works', async () => {
      const individualRadio = screen.getByLabelText('Individual Users');
      fireEvent.click(individualRadio);

      await waitFor(() => {
        const searchInput = screen.getByPlaceholderText('Search users by name or department...');
        fireEvent.change(searchInput, { target: { value: 'John' } });
        expect(screen.getByText(/John Doe/)).toBeInTheDocument();
      });
    });
  });

  describe('Risk Score Integration', () => {
    beforeEach(async () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => expect(riskService.getOrganizationRiskOverview).toHaveBeenCalled());
      fireEvent.click(screen.getByText('User Details'));
    });

    test('displays risk scores with proper color coding', async () => {
      await waitFor(() => {
        expect(screen.getByText('75/100')).toBeInTheDocument();
        expect(screen.getByText('45/100')).toBeInTheDocument();
        expect(screen.getByText('30/100')).toBeInTheDocument();
      });
    });
  });

  describe('Accessibility', () => {
    test('has proper modal structure', async () => {
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      expect(screen.getByText('Training Performance Analytics')).toBeInTheDocument();
    });
  });

  describe('Edge Cases', () => {
    test('handles empty risk data', async () => {
      riskService.getOrganizationRiskOverview.mockResolvedValue({ organization_risk_overview: [] });
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);

      await waitFor(() => {
        expect(screen.getByText('Total Users')).toBeInTheDocument();
        expect(screen.getByText('0')).toBeInTheDocument();
      });
    });

    test('handles missing data fields', async () => {
      const incompleteData = {
        organization_risk_overview: [
          { name: 'Test User', role: 'EMPLOYEE' }
        ]
      };
      riskService.getOrganizationRiskOverview.mockResolvedValue(incompleteData);
      
      render(<UserProgressModal isOpen={true} onClose={jest.fn()} />);
      fireEvent.click(screen.getByText('User Details'));

      await waitFor(() => {
        expect(screen.getByText('N/A')).toBeInTheDocument();
      });
    });
  });
});