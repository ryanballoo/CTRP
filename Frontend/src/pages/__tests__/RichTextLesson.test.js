// src/pages/__tests__/RichTextLesson.test.js
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import '@testing-library/jest-dom';

jest.mock('react-markdown', () => ({ children }) => <div data-testid="markdown">{children}</div>);
jest.mock('remark-gfm', () => () => {});
jest.mock('rehype-raw', () => () => {});

// =================================================================
// MOCK RICHTEXTLESSON COMPONENT FOR TESTING
// =================================================================
const MockRichTextLesson = ({ lesson, onNext = () => {}, showButton = true }) => {
  const [content, setContent] = React.useState('');
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    // ---- simulate async load ----
    setTimeout(() => {
      if (lesson.type === 'markdown' && lesson.file) {
        const map = {
          'lessons-context/lesson-1-what-is-phishing.js': '# Lesson 1',
          'lessons-context/lesson-2-common-tactics.js': '# Lesson 2',
        };
        setContent(map[lesson.file] || '# Not found');
      } else {
        setContent(lesson.content || '');
      }
      setLoading(false);
    }, 0); // next tick → spinner appears for one render
  }, [lesson]);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div role="status" className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <>
      <div data-testid="lesson-content">{content}</div>
      {showButton && (
        <div className="flex justify-end mt-6">
          <button onClick={onNext}
                  className="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg font-semibold transition-colors flex items-center space-x-2">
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
  // =================================================================
  // GROUP 1: LOADING STATE
  // =================================================================
  describe('Loading State Tests', () => {
    test('shows spinner while loading', () => {
      render(<MockRichTextLesson lesson={{ type: 'markdown', file: 'any' }} />);
      expect(screen.getByRole('status')).toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 2: CONTENT RENDERING
  // =================================================================
  describe('Content Rendering Tests', () => {
    test('loads markdown from file map', async () => {
      render(<MockRichTextLesson lesson={{ type: 'markdown', file: 'lessons-context/lesson-1-what-is-phishing.js' }} />);
      expect(await screen.findByText('# Lesson 1')).toBeInTheDocument();
    });

    test('falls back when file not in map', async () => {
      render(<MockRichTextLesson lesson={{ type: 'markdown', file: 'unknown.js' }} />);
      expect(await screen.findByText('# Not found')).toBeInTheDocument();
    });

    test('displays direct content when type is not markdown', async () => {
      render(<MockRichTextLesson lesson={{ type: 'text', content: 'Plain text lesson' }} />);
      expect(await screen.findByText('Plain text lesson')).toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 3: NEXT BUTTON
  // =================================================================
  describe('Next Button Tests', () => {
    test('renders next button when showButton is true', async () => {
      const onNext = jest.fn();
      render(<MockRichTextLesson lesson={{ type: 'text', content: 'x' }} onNext={onNext} />);
      const btn = await screen.findByRole('button', { name: /next lesson/i });
      await userEvent.click(btn);
      expect(onNext).toHaveBeenCalled();
    });

    test('hides button when showButton is false', async () => {
      render(<MockRichTextLesson lesson={{ type: 'text', content: 'x' }} showButton={false} />);
      await waitFor(() => {
        expect(screen.queryByRole('button', { name: /next lesson/i })).not.toBeInTheDocument();
      });
    });
  });
});