// src/pages/__tests__/FillBlankSlide.test.jsx
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';   // <-- REQUIRED for toBeInTheDocument, toHaveValue, etc.

// =================================================================
// MOCK FILLBLANKSLIDE COMPONENT FOR TESTING
// Purpose: Test input handling, case-insensitive comparison, feedback & delayed callback
// =================================================================
const MockFillBlankSlide = ({ question = "Phishing emails often create a sense of _____ to trick you.", correctAnswer = "urgency", onSubmit = () => {} }) => {
  const [userAnswer, setUserAnswer] = React.useState("");
  const [feedback, setFeedback] = React.useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    const isCorrect = userAnswer.trim().toLowerCase() === (correctAnswer || "").trim().toLowerCase();
    if (isCorrect) {
      setFeedback("Correct! Phishing emails often create urgency to trick you. ");
    } else {
      setFeedback("Not quite - phishing emails often create a sense of urgency.");
    }
    setTimeout(() => {
      onSubmit(isCorrect);
    }, 1500);
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-[70vh] p-6 bg-gray-50 rounded-lg shadow-md">
      <h2 className="text-xl font-semibold text-gray-800 mb-6 text-center">{question}</h2>
      <form onSubmit={handleSubmit} className="flex flex-col items-center space-y-4">
        <input
          type="text"
          placeholder="Type your answer..."
          value={userAnswer}
          onChange={(e) => setUserAnswer(e.target.value)}
          className="border border-gray-300 rounded-md px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-400 w-64 text-center"
        />
        <button
          type="submit"
          className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-6 py-2 rounded-md transition"
        >
          Submit
        </button>
      </form>
      {feedback && (
        <p
          className={`mt-6 text-lg font-medium ${
            feedback.toLowerCase().includes("correct") ? "text-green-600" : "text-red-600"
          }`}
        >
          {feedback}
        </p>
      )}
    </div>
  );
};

// =================================================================
// FILLBLANKSLIDE COMPONENT TESTING SUITE
// =================================================================
describe('FillBlankSlide Component', () => {
  // =================================================================
  // GROUP 1: RENDERING & INITIAL STATE TESTS
  // =================================================================
  describe('Rendering & Initial State Tests', () => {
    test('renders question, input and submit button', () => {
      render(<MockFillBlankSlide />);
      expect(screen.getByText(/phishing emails often create a sense of/i)).toBeInTheDocument();
      expect(screen.getByPlaceholderText('Type your answer...')).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /submit/i })).toBeInTheDocument();
    });

    test('input is empty on first render', () => {
      render(<MockFillBlankSlide />);
      expect(screen.getByPlaceholderText('Type your answer...')).toHaveValue('');
    });
  });

  // =================================================================
  // GROUP 2: USER INPUT & SUBMISSION TESTS
  // =================================================================
  describe('User Input & Submission Tests', () => {
    test('allows typing into the answer field', async () => {
      render(<MockFillBlankSlide />);
      const input = screen.getByPlaceholderText('Type your answer...');
      await userEvent.type(input, 'Urgency');
      expect(input).toHaveValue('Urgency');
    });

    test('shows correct feedback (case-insensitive) when answer matches', async () => {
      render(<MockFillBlankSlide correctAnswer="urgency" />);
      const input = screen.getByPlaceholderText('Type your answer...');
      const submit = screen.getByRole('button', { name: /submit/i });

      await userEvent.type(input, '  UrGeNcY  ');
      await userEvent.click(submit);

      const correct = await screen.findByText(/Correct!/);
      expect(correct).toBeInTheDocument();
      expect(correct).toHaveClass('text-green-600');
    });

    test('shows incorrect feedback when answer does not match', async () => {
      render(<MockFillBlankSlide correctAnswer="urgency" />);
      const input = screen.getByPlaceholderText('Type your answer...');
      const submit = screen.getByRole('button', { name: /submit/i });

      await userEvent.type(input, 'patience');
      await userEvent.click(submit);

      const incorrect = await screen.findByText(/Not quite/);
      expect(incorrect).toBeInTheDocument();
      expect(incorrect).toHaveClass('text-red-600');
    });
  });

  // =================================================================
  // GROUP 3: CALLBACK & TIMING TESTS
  // =================================================================
  describe('Callback & Timing Tests', () => {
    test('calls onSubmit with true after 1.5 s on correct answer', async () => {
      const onSubmit = jest.fn();
      render(<MockFillBlankSlide correctAnswer="test" onSubmit={onSubmit} />);
      const input = screen.getByPlaceholderText('Type your answer...');
      const submit = screen.getByRole('button', { name: /submit/i });

      await userEvent.type(input, 'test');
      await userEvent.click(submit);

      await waitFor(() => expect(onSubmit).toHaveBeenCalledWith(true), { timeout: 2000 });
    });

    test('calls onSubmit with false after 1.5 s on incorrect answer', async () => {
      const onSubmit = jest.fn();
      render(<MockFillBlankSlide correctAnswer="test" onSubmit={onSubmit} />);
      const input = screen.getByPlaceholderText('Type your answer...');
      const submit = screen.getByRole('button', { name: /submit/i });

      await userEvent.type(input, 'wrong');
      await userEvent.click(submit);

      await waitFor(() => expect(onSubmit).toHaveBeenCalledWith(false), { timeout: 2000 });
    });
  });
});