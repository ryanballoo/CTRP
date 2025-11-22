// Frontend/src/components/user/trainingmodcomponents/RichTextLesson.jsx
import React, { useEffect, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeRaw from 'rehype-raw';

// Import JS files directly
import lesson1Content from '../../../assets/lessons-context/lesson-1-what-is-phishing.js';
import lesson2Content from '../../../assets/lessons-context/lesson-2-common-tactics.js';
import lesson3Content from '../../../assets/lessons-context/lesson-3-spotting-phishing.js';
import lessonSE1 from '../../../assets/lessons-context/lesson-se-1-what-is-se.js';
import lessonSE2 from '../../../assets/lessons-context/lesson-se-2-common-tactics.js';
import lessonSE3 from '../../../assets/lessons-context/lesson-se-3-how-to-defend.js';
import lessonPW1 from '../../../assets/lessons-context/lesson-pw-1-why-passwords-matter.js';
import lessonPW2 from '../../../assets/lessons-context/lesson-pw-2-create-strong-passwords.js';
import lessonPW3 from '../../../assets/lessons-context/lesson-pw-3-mfa-and-beyond.js';

const RichTextLesson = ({ lesson, onNext, showButton = true, isLastLesson = false }) => {
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadLesson = () => {
      if (lesson.type === 'markdown' && lesson.file) {
        const contentMap = {
          'lessons-context/lesson-1-what-is-phishing.js': lesson1Content,
          'lessons-context/lesson-2-common-tactics.js': lesson2Content,
          'lessons-context/lesson-3-spotting-phishing.js': lesson3Content,
          'lessons-context/lesson-se-1-what-is-se.js': lessonSE1,
          'lessons-context/lesson-se-2-common-tactics.js': lessonSE2,
          'lessons-context/lesson-se-3-how-to-defend.js': lessonSE3,
          'lessons-context/lesson-pw-1-why-passwords-matter.js': lessonPW1,
          'lessons-context/lesson-pw-2-create-strong-passwords.js': lessonPW2,
          'lessons-context/lesson-pw-3-mfa-and-beyond.js': lessonPW3,
        };
        
        setContent(contentMap[lesson.file] || '# Lesson content not available');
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
    <ReactMarkdown 
      remarkPlugins={[remarkGfm]}
      rehypePlugins={[rehypeRaw]} // ← THIS ALLOWS <iframe>
      components={{
        iframe: ({ node, ...props }) => (
          <div className="my-8 -mx-6">
            <iframe
              {...props}
              title="Phishing Video"
              className="w-full rounded-lg shadow-2xl border border-gray-700"
              style={{ height: '400px' }}
              loading="lazy"
              allowFullScreen
            />
          </div>
        )
      }}
    >
      {content}
    </ReactMarkdown>

    {showButton && (
      <div className="flex justify-end mt-6">
        <button
          onClick={onNext}
          className="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg font-semibold transition-colors flex items-center space-x-2"
        >
          <span>{isLastLesson ? 'Move to Quiz' : 'Next Lesson'}</span>
        </button>
      </div>
    )}
  </>
  );
};

export default RichTextLesson;