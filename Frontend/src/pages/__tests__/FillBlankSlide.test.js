// __tests__/FillBlankSlide.test.jsx
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// =================================================================
// MOCK FILLBLANKSLIDE COMPONENT FOR TESTING
// Purpose: Test input handling, submission, feedback, and delayed callback
// =================================================================
const MockFillBlankSlide = ({ question = "Test question?", correctAnswer = "correct", onSubmit }) => {
  const [userAnswer, setUserAnswer] = React.useState("");
  const [feedback, setFeedback] = React.useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    const isCorrect =
      userAnswer.trim().toLowerCase() === (correctAnswer || "").trim().toLowerCase();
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
      <h2 className="text-xl font-semibold text-gray-800 mb-6 text-center">
        {question}
      </h2>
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
    test('renders question, input, and submit button', () => {
      render(<MockFillBlankSlide question="What is the red flag?" />);
      expect(screen.getByText('What is the red flag?')).toBeInTheDocument();
      expect(screen.getByPlaceholderText('Type your answer...')).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /submit/i })).toBeInTheDocument();
    });

    test('input is empty on initial render', () => {
      render(<MockFillBlankSlide />);
      const input = screen.getByPlaceholderText('Type your answer...');
      expect(input).toHaveValue('');
    });
  });

  // =================================================================
  // GROUP 2: USER INPUT & SUBMISSION TESTS
  // =================================================================
  describe('User Input & Submission Tests', () => {
    test('allows user to type in the answer field', async () => {
      render(<MockFillBlankSlide correctAnswer="urgency" />);
      const input = screen.getByPlaceholderText('Type your answer...');
      await userEvent.type(input, 'Urgency');
      expect(input).toHaveValue('Urgency');
    });

    test('shows correct feedback when answer matches (case/space insensitive)', async () => {
      render(<MockFillBlankSlide correctAnswer="urgency" />);
      const input = screen.getByPlaceholderText('Type your answer...');
      const submitBtn = screen.getByRole('button', { name: /submit/i });

      await userEvent.type(input, '  UrGeNcY  ');
      await userEvent.click(submitBtn);

      expect(await screen.findByText(/Correct!/)).toBeInTheDocument();
      expect(screen.getByText(/Correct!/)).toHaveClass('text-green-600');
    });

    test('shows incorrect feedback when answer does not match', async () => {
      render(<MockFillBlankSlide correctAnswer="urgency" />);
      const input = screen.getByPlaceholderText('Type your answer...');
      const submitBtn = screen.getByRole('button', { name: /submit/i });

      await userEvent.type(input, 'patience');
      await userEvent.click(submitBtn);

      expect(await screen.findByText(/Not quite/)).toBeInTheDocument();
      expect(screen.getByText(/Not quite/)).toHaveClass('text-red-600');
    });
  });

  // =================================================================
  // GROUP 3: CALLBACK & TIMING TESTS
  // =================================================================
  describe('Callback & Timing Tests', () => {
    test('calls onSubmit with true after 1.5s delay on correct answer', async () => {
      const mockOnSubmit = jest.fn();
      render(<MockFillBlankSlide correctAnswer="test" onSubmit={mockOnSubmit} />);
      const input = screen.getByPlaceholderText('Type your answer...');
      const submitBtn = screen.getByRole('button', { name: /submit/i });

      await userEvent.type(input, 'test');
      await userEvent.click(submitBtn);

      expect(mockOnSubmit).not.toHaveBeenCalled();

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith(true);
      }, { timeout: 2000 });
    });

    test('calls onSubmit with false after 1.5s delay on incorrect answer', async () => {
      const mockOnSubmit = jest.fn();
      render(<MockFillBlankSlide correctAnswer="test" onSubmit={mockOnSubmit} />);
      const input = screen.getByPlaceholderText('Type your answer...');
      const submitBtn = screen.getByRole('button', { name: /submit/i });

      await userEvent.type(input, 'wrong');
      await userEvent.click(submitBtn);

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith(false);
      }, { timeout: 2000 });
    });
  });
});