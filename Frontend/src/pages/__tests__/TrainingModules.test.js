// __tests__/pages/user/TrainingModules.test.jsx
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';

// ---------- MOCKS ----------
jest.mock('../../components/user/Sidebar', () => () => <div>Sidebar</div>);
jest.mock('../../components/user/training/ModuleCard', () => ({ module, onClick }) => (
  <div data-testid={`module-${module.id}`} onClick={onClick}>{module.title}</div>
));
jest.mock('../../components/user/trainingmodcomponents/FillBlankSlide', () => () => <div>FillBlankSlide</div>);

// service mock
jest.mock('../../services/trainingModules', () => ({
  trainingModulesService: {
    getModules: jest.fn(() => [
      { id: 4, title: 'Is this email phishing or legitimate?', slideFlow: [{ type: 'fill-blank' }] },
      { id: 5, title: 'Social Engineering Awareness', slideFlow: [] },
    ]),
    getProgress: jest.fn(() => ({})),
  },
}));

import TrainingModules from '../../src/pages/user/TrainingModules';
import { trainingModulesService } from '../../services/trainingModules';

describe('TrainingModules Page', () => {
  // =================================================================
  // GROUP 1: MODULE LIST
  // =================================================================
  describe('Module List Tests', () => {
    test('loads and displays module cards', async () => {
      render(<MemoryRouter><TrainingModules /></MemoryRouter>);
      expect(await screen.findByText('Is this email phishing or legitimate?')).toBeInTheDocument();
      expect(screen.getByText('Social Engineering Awareness')).toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 2: START INTERACTIVE FLOW
  // =================================================================
  describe('Start Interactive Flow Tests', () => {
    test('clicking a module card opens its first slide', async () => {
      render(<MemoryRouter><TrainingModules /></MemoryRouter>);
      const card = await screen.findByTestId('module-4');
      await userEvent.click(card);
      expect(await screen.findByText('FillBlankSlide')).toBeInTheDocument();
    });
  });
});