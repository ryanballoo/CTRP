import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import RiskAnalysisModal from '../RiskAnalysisModal';
import { riskService } from '../../../../services/riskService';

// Mock the risk service
jest.mock('../../../../services/riskService');

// Mock recharts
jest.mock('recharts', () => ({
  BarChart: ({ children }) => <div data-testid="bar-chart">{children}</div>,
  LineChart: ({ children }) => <div data-testid="line-chart">{children}</div>,
  Bar: () => <div data-testid="bar" />,
  Line: () => <div data-testid="line" />,
  XAxis: () => <div data-testid="x-axis" />,
  YAxis: () => <div data-testid="y-axis" />,
  CartesianGrid: () => <div data-testid="cartesian-grid" />,
  Tooltip: () => <div data-testid="tooltip" />,
  ResponsiveContainer: ({ children }) => <div data-testid="responsive-container">{children}</div>
}));

const mockRiskData = {
  organization_risk_overview: [
    {
      name: 'John Doe',
      department: 'IT',
      current_risk_score: 75,
      last_assessment: '2024-01-15'
    },
    {
      name: 'Jane Smith',
      department: 'HR',
      current_risk_score: 45,
      last_assessment: '2024-01-10'
    },
    {
      name: 'Bob Wilson',
      department: 'IT',
      current_risk_score: 85,
      last_assessment: '2024-01-12'
    }
  ]
};

describe('RiskAnalysisModal', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('Modal Rendering', () => {
    test('renders modal when open', () => {
      riskService.getOrganizationRiskOverview.mockResolvedValue(mockRiskData);
      
      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);
      
      expect(screen.getByText('Risk Analysis Dashboard')).toBeInTheDocument();
    });

    test('does not render when closed', () => {
      render(<RiskAnalysisModal isOpen={false} onClose={jest.fn()} />);
      
      expect(screen.queryByText('Risk Analysis Dashboard')).not.toBeInTheDocument();
    });
  });

  describe('Data Loading', () => {
    test('shows loading state initially', async () => {
      riskService.getOrganizationRiskOverview.mockImplementation(() => 
        new Promise(resolve => setTimeout(() => resolve(mockRiskData), 100))
      );

      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);
      
      expect(screen.getByText('Loading...')).toBeInTheDocument();
    });

    test('loads and displays risk data', async () => {
      riskService.getOrganizationRiskOverview.mockResolvedValue(mockRiskData);

      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);

      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
        expect(screen.getByText('Bob Wilson')).toBeInTheDocument();
        // Jane Smith has score 45, so won't appear in high-risk tab (≥70)
        expect(screen.queryByText('Jane Smith')).not.toBeInTheDocument();
      });
    });

    test('handles API error', async () => {
      riskService.getOrganizationRiskOverview.mockRejectedValue(new Error('API Error'));

      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);

      await waitFor(() => {
        expect(screen.getByText('Failed to load risk data')).toBeInTheDocument();
      });
    });
  });

  describe('Tab Navigation', () => {
    beforeEach(async () => {
      riskService.getOrganizationRiskOverview.mockResolvedValue(mockRiskData);
      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => screen.getByText('John Doe'));
    });

    test('switches to departments tab', () => {
      fireEvent.click(screen.getByText('Department Analysis'));
      expect(screen.getByTestId('bar-chart')).toBeInTheDocument();
    });

    test('switches to trends tab', () => {
      fireEvent.click(screen.getByText('Risk Trends'));
      expect(screen.getByTestId('line-chart')).toBeInTheDocument();
    });

    test('switches to recommendations tab', () => {
      fireEvent.click(screen.getByText('Action Items'));
      expect(screen.getByText('Immediate Training for High-Risk Users')).toBeInTheDocument();
    });
  });

  describe('High Risk Users Tab', () => {
    beforeEach(async () => {
      riskService.getOrganizationRiskOverview.mockResolvedValue(mockRiskData);
      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => screen.getByText('John Doe'));
    });

    test('displays high risk users correctly', () => {
      expect(screen.getByText('Bob Wilson')).toBeInTheDocument();
      expect(screen.getByText('85/100')).toBeInTheDocument();
    });

    test('shows critical risk alert', () => {
      expect(screen.getByText('Critical Risk Alert')).toBeInTheDocument();
      expect(screen.getByText(/employees have risk scores ≥ 70/)).toBeInTheDocument();
    });

    test('shows no high risk message when none exist', async () => {
      const lowRiskData = {
        organization_risk_overview: [
          { name: 'Safe User', department: 'IT', current_risk_score: 30, last_assessment: '2024-01-15' }
        ]
      };
      
      riskService.getOrganizationRiskOverview.mockResolvedValue(lowRiskData);
      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);

      await waitFor(() => {
        expect(screen.getByText('No high-risk employees found. Great job!')).toBeInTheDocument();
      });
    });
  });

  describe('Trends Tab', () => {
    beforeEach(async () => {
      riskService.getOrganizationRiskOverview.mockResolvedValue(mockRiskData);
      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => screen.getByText('John Doe'));
      fireEvent.click(screen.getByText('Risk Trends'));
    });

    test('renders trend period selectors', () => {
      expect(screen.getByText('3 months')).toBeInTheDocument();
      expect(screen.getByText('6 months')).toBeInTheDocument();
      expect(screen.getByText('12 months')).toBeInTheDocument();
    });

    test('changes trend period', () => {
      const threeMonthButton = screen.getByText('3 months');
      fireEvent.click(threeMonthButton);
      expect(threeMonthButton).toHaveClass('bg-blue-600');
    });

    test('displays trend metrics', () => {
      expect(screen.getByText('Current Month Trend')).toBeInTheDocument();
      expect(screen.getByText('High Risk Count')).toBeInTheDocument();
      expect(screen.getByText('Risk Reduction Target')).toBeInTheDocument();
    });
  });

  describe('Department Analysis', () => {
    beforeEach(async () => {
      riskService.getOrganizationRiskOverview.mockResolvedValue(mockRiskData);
      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);
      await waitFor(() => screen.getByText('John Doe'));
      fireEvent.click(screen.getByText('Department Analysis'));
    });

    test('displays department risk chart', () => {
      expect(screen.getByTestId('bar-chart')).toBeInTheDocument();
    });

    test('shows department summary table', () => {
      expect(screen.getByText('Department Risk Summary')).toBeInTheDocument();
      expect(screen.getByText('IT')).toBeInTheDocument();
      expect(screen.getByText('HR')).toBeInTheDocument();
    });
  });

  describe('Edge Cases', () => {
    test('handles empty data gracefully', async () => {
      riskService.getOrganizationRiskOverview.mockResolvedValue({ organization_risk_overview: [] });
      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);

      await waitFor(() => {
        expect(screen.getByText('No high-risk employees found. Great job!')).toBeInTheDocument();
      });
    });

    test('handles missing department data', async () => {
      const dataWithoutDepartment = {
        organization_risk_overview: [
          { name: 'No Dept User', current_risk_score: 50, last_assessment: '2024-01-15' }
        ]
      };
      
      riskService.getOrganizationRiskOverview.mockResolvedValue(dataWithoutDepartment);
      render(<RiskAnalysisModal isOpen={true} onClose={jest.fn()} />);

      await waitFor(() => {
        fireEvent.click(screen.getByText('Department Analysis'));
        expect(screen.getByText('Unknown')).toBeInTheDocument();
      });
    });
  });
});