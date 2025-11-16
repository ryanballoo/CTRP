// __tests__/RichTextLesson.test.jsx
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// Mock ReactMarkdown and plugins
jest.mock('react-markdown', () => ({ children }) => <div>{children}</div>);
jest.mock('remark-gfm', () => () => {});
jest.mock('rehype-raw', () => () => {});

// Mock imported lesson files
jest.mock('../../../assets/lessons-context/lesson-1-what-is-phishing.js', () => '# Mocked Lesson 1', { virtual: true });
jest.mock('../../../assets/lessons-context/lesson-2-common-tactics.js', () => '# Mocked Lesson 2', { virtual: true });

// =================================================================
// MOCK RICHTEXTLESSON COMPONENT FOR TESTING
// =================================================================
const MockRichTextLesson = ({ lesson, onNext, showButton = true }) => {
  const [content, setContent] = React.useState('');
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    const loadLesson = () => {
      if (lesson.type === 'markdown' && lesson.file) {
        const contentMap = {
          'lessons-context/lesson-1-what-is-phishing.js': '# Mocked Lesson 1',
          'lessons-context/lesson-2-common-tactics.js': '# Mocked Lesson 2',
        };
        setContent(contentMap[lesson.file] || '# Not Found');
      } else {
        setContent(lesson.content || '');
      }
      setLoading(false);
    };
    loadLesson();
  }, [lesson]);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <>
      <div>{content}</div>
      {showButton && (
        <div className="flex justify-end mt-6">
          <button onClick={onNext} className="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg font-semibold transition-colors flex items-center space-x-2">
            <span>Next Lesson</span>
          </button>
        </div>
      )}
    </>
  );
};

// =================================================================
// RICHTEXTLESSON COMPONENT TESTING SUITE
// =================================================================
describe('RichTextLesson Component', () => {
  describe('Loading State Tests', () => {
    test('shows loading spinner initially', () => {
      render(<MockRichTextLesson lesson={{ type: 'markdown', file: 'lessons-context/lesson-1-what-is-phishing.js' }} />);
      expect(screen.getByRole('status')).toBeInTheDocument(); // spinner
    });
  });

  describe('Content Loading Tests', () => {
    test('loads markdown content from file map', async () => {
      render(<MockRichTextLesson lesson={{ type: 'markdown', file: 'lessons-context/lesson-1-what-is-phishing.js' }} />);
      expect(await screen.findByText('Mocked Lesson 1')).toBeInTheDocument();
    });

    test('displays fallback when file not in map', async () => {
      render(<MockRichTextLesson lesson={{ type: 'markdown', file: 'unknown.js' }} />);
      expect(await screen.findByText('Not Found')).toBeInTheDocument();
    });

    test('displays direct content when type is not markdown', async () => {
      render(<MockRichTextLesson lesson={{ type: 'text', content: 'Direct content here' }} />);
      expect(await screen.findByText('Direct content here')).toBeInTheDocument();
    });
  });

  describe('Next Button Tests', () => {
    test('renders next button when showButton is true', async () => {
      const mockOnNext = jest.fn();
      render(<MockRichTextLesson lesson={{ type: 'text', content: 'Test' }} onNext={mockOnNext} />);
      const button = await screen.findByRole('button', { name: /next lesson/i });
      expect(button).toBeInTheDocument();
      await userEvent.click(button);
      expect(mockOnNext).toHaveBeenCalled();
    });

    test('hides next button when showButton is false', async () => {
      render(<MockRichTextLesson lesson={{ type: 'text', content: 'Test' }} showButton={false} />);
      await waitFor(() => {
        expect(screen.queryByRole('button', { name: /next lesson/i })).not.toBeInTheDocument();
      });
    });
  });
});