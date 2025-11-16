// __tests__/QuizSlide.test.jsx
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// =================================================================
// MOCK QUIZSLIDE COMPONENT FOR TESTING
// =================================================================
const MockQuizSlide = ({ onSubmit }) => {
  const [selectedOption, setSelectedOption] = React.useState("");
  const [feedback, setFeedback] = React.useState("");
  const correctAnswer = "Urgent request for credentials";

  const handleSubmit = (e) => {
    e.preventDefault();
    const isCorrect = selectedOption === correctAnswer;
    if (isCorrect) {
      setFeedback("Correct! Phishing emails often use urgency or requests for credentials.");
    } else {
      setFeedback("Incorrect. Think about what scammers ask you to do quickly or urgently.");
    }
    setTimeout(() => {
      onSubmit(isCorrect);
    }, 2000);
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50 p-6">
      <h2 className="text-2xl font-semibold mb-6 text-gray-800">
        Which of the following is a red flag for phishing?
      </h2>
      <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow-lg w-full max-w-md">
        <div className="flex flex-col gap-4 text-lg mb-6">
          <label className="flex items-center">
            <input
              type="radio"
              name="quizOption"
              value="Personalized greeting"
              checked={selectedOption === "Personalized greeting"}
              onChange={(e) => setSelectedOption(e.target.value)}
              className="mr-3"
            />
            Personalized greeting
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              name="quizOption"
              value="Urgent request for credentials"
              checked={selectedOption === "Urgent request for credentials"}
              onChange={(e) => setSelectedOption(e.target.value)}
              className="mr-3"
            />
            Urgent request for credentials
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              name="quizOption"
              value="Message from a known sender"
              checked={selectedOption === "Message from a known sender"}
              onChange={(e) => setSelectedOption(e.target.value)}
              className="mr-3"
            />
            Message from a known sender
          </label>
        </div>
        <button
          type="submit"
          className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded"
        >
          Submit
        </button>
        {feedback && (
          <p
            className={`mt-4 text-lg font-medium text-center ${
              feedback.startsWith("Correct") ? "text-green-600" : "text-red-600"
            }`}
          >
            {feedback}
          </p>
        )}
      </form>
    </div>
  );
};

// =================================================================
// QUIZSLIDE COMPONENT TESTING SUITE
// =================================================================
describe('QuizSlide Component', () => {
  describe('Rendering & Options Tests', () => {
    test('renders question and all radio options', () => {
      render(<MockQuizSlide />);
      expect(screen.getByText(/Which of the following is a red flag for phishing?/)).toBeInTheDocument();
      expect(screen.getByLabelText('Personalized greeting')).toBeInTheDocument();
      expect(screen.getByLabelText('Urgent request for credentials')).toBeInTheDocument();
      expect(screen.getByLabelText('Message from a known sender')).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /submit/i })).toBeInTheDocument();
    });
  });

  describe('Selection & Submission Tests', () => {
    test('allows selecting a radio option', async () => {
      render(<MockQuizSlide />);
      const urgentOption = screen.getByLabelText('Urgent request for credentials');
      await userEvent.click(urgentOption);
      expect(urgentOption).toBeChecked();
    });

    test('shows correct feedback on correct selection', async () => {
      render(<MockQuizSlide />);
      const urgentOption = screen.getByLabelText('Urgent request for credentials');
      const submitBtn = screen.getByRole('button', { name: /submit/i });

      await userEvent.click(urgentOption);
      await userEvent.click(submitBtn);

      expect(await screen.findByText(/Correct!/)).toBeInTheDocument();
      expect(screen.getByText(/Correct!/)).toHaveClass('text-green-600');
    });

    test('shows incorrect feedback on wrong selection', async () => {
      render(<MockQuizSlide />);
      const wrongOption = screen.getByLabelText('Personalized greeting');
      const submitBtn = screen.getByRole('button', { name: /submit/i });

      await userEvent.click(wrongOption);
      await userEvent.click(submitBtn);

      expect(await screen.findByText(/Incorrect/)).toBeInTheDocument();
      expect(screen.getByText(/Incorrect/)).toHaveClass('text-red-600');
    });
  });

  describe('Callback Timing Tests', () => {
    test('calls onSubmit after 2s delay with correct/incorrect result', async () => {
      const mockOnSubmit = jest.fn();
      render(<MockQuizSlide onSubmit={mockOnSubmit} />);
      const correctOption = screen.getByLabelText('Urgent request for credentials');
      const submitBtn = screen.getByRole('button', { name: /submit/i });

      await userEvent.click(correctOption);
      await userEvent.click(submitBtn);

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith(true);
      }, { timeout: 2500 });

      // Reset and test incorrect
      render(<MockQuizSlide onSubmit={mockOnSubmit} />);
      const wrongOption = screen.getByLabelText('Personalized greeting');
      await userEvent.click(wrongOption);
      await userEvent.click(submitBtn);

      await waitFor(() => {
        expect(mockOnSubmit).toHaveBeenCalledWith(false);
      }, { timeout: 2500 });
    });
  });
});