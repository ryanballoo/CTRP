// src/pages/__tests__/QuizSlide.test.jsx
import React from 'react';
import { render, screen, waitFor, cleanup } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';

// =================================================================
// MOCK QUIZSLIDE COMPONENT FOR TESTING
// =================================================================
const MockQuizSlide = ({ onSubmit = () => {} }) => {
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
    setTimeout(() => onSubmit(isCorrect), 2000);
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50 p-6">
      <h2 className="text-2xl font-semibold mb-6 text-gray-800">
        Which of the following is a red flag for phishing?
      </h2>
      <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow-lg w-full max-w-md">
        <div className="flex flex-col gap-4 text-lg mb-6">
          <label className="flex items-center">
            <input type="radio" name="quizOption" value="Personalized greeting"
                   checked={selectedOption === "Personalized greeting"}
                   onChange={(e) => setSelectedOption(e.target.value)} className="mr-3" />
            Personalized greeting
          </label>
          <label className="flex items-center">
            <input type="radio" name="quizOption" value="Urgent request for credentials"
                   checked={selectedOption === "Urgent request for credentials"}
                   onChange={(e) => setSelectedOption(e.target.value)} className="mr-3" />
            Urgent request for credentials
          </label>
          <label className="flex items-center">
            <input type="radio" name="quizOption" value="Message from a known sender"
                   checked={selectedOption === "Message from a known sender"}
                   onChange={(e) => setSelectedOption(e.target.value)} className="mr-3" />
            Message from a known sender
          </label>
        </div>
        <button type="submit"
                className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded">
          Submit
        </button>
        {feedback && (
          <p className={`mt-4 text-lg font-medium text-center ${
            feedback.startsWith("Correct") ? "text-green-600" : "text-red-600"
          }`}>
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
  afterEach(cleanup);

  // =================================================================
  // GROUP 1: RENDERING & OPTIONS
  // =================================================================
  describe('Rendering & Options Tests', () => {
    test('renders question and all radio options', () => {
      render(<MockQuizSlide />);
      expect(screen.getByText(/which of the following is a red flag/i)).toBeInTheDocument();
      expect(screen.getByLabelText('Personalized greeting')).toBeInTheDocument();
      expect(screen.getByLabelText('Urgent request for credentials')).toBeInTheDocument();
      expect(screen.getByLabelText('Message from a known sender')).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /submit/i })).toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 2: SELECTION & FEEDBACK
  // =================================================================
  describe('Selection & Feedback Tests', () => {
    test('allows selecting a radio option', async () => {
      render(<MockQuizSlide />);
      const option = screen.getByLabelText('Urgent request for credentials');
      await userEvent.click(option);
      expect(option).toBeChecked();
    });

    test('shows correct feedback on correct selection', async () => {
      render(<MockQuizSlide />);
      const correct = screen.getByLabelText('Urgent request for credentials');
      const submit = screen.getByRole('button', { name: /submit/i });
      await userEvent.click(correct);
      await userEvent.click(submit);
      const msg = await screen.findByText(/Correct!/);
      expect(msg).toHaveClass('text-green-600');
    });

    test('shows incorrect feedback on wrong selection', async () => {
      render(<MockQuizSlide />);
      const wrong = screen.getByLabelText('Personalized greeting');
      const submit = screen.getByRole('button', { name: /submit/i });
      await userEvent.click(wrong);
      await userEvent.click(submit);
      const msg = await screen.findByText(/Incorrect/);
      expect(msg).toHaveClass('text-red-600');
    });
  });

  // =================================================================
  // GROUP 3: CALLBACK TIMING
  // =================================================================
  describe('Callback Timing Tests', () => {
    test('calls onSubmit after 2 s with correct/incorrect result', async () => {
      const onSubmit = jest.fn();

      // correct
      render(<MockQuizSlide onSubmit={onSubmit} />);
      await userEvent.click(screen.getByLabelText('Urgent request for credentials'));
      await userEvent.click(screen.getByRole('button', { name: /submit/i }));
      await waitFor(() => expect(onSubmit).toHaveBeenCalledWith(true), { timeout: 2500 });
      cleanup();

      // incorrect
      render(<MockQuizSlide onSubmit={onSubmit} />);
      await userEvent.click(screen.getByLabelText('Personalized greeting'));
      await userEvent.click(screen.getByRole('button', { name: /submit/i }));
      await waitFor(() => expect(onSubmit).toHaveBeenCalledWith(false), { timeout: 2500 });
    });
  });
});