// Frontend/src/services/trainingModules.js
/**
 * Mock training modules service
 * Provides CRUD operations for training modules with localStorage persistence
 * No backend integration - all data is mocked and stored locally
 */

// Mock data based on the reference image
const MOCK_MODULES = [
  {
    id: 1,
    title: "Cybersecurity Basics",
    description: "Learn the fundamental concepts of cybersecurity, including common threats and basic protection measures.",
    estimatedTime: 10, // minutes
    difficulty: "Beginner",
    category: "Security Fundamentals",
    color: "blue",
    lessons: [
      {
        id: 1,
        title: "Introduction to Cybersecurity",
        content: "Welcome to cybersecurity basics. In this lesson, we'll explore what cybersecurity means and why it's important...",
        type: "text",
        duration: 3
      },
      {
        id: 2,
        title: "Common Threats",
        content: "Learn about malware, viruses, and other common cyber threats that organizations face today...",
        type: "text",
        duration: 4
      },
      {
        id: 3,
        title: "Basic Protection",
        content: "Discover essential protection measures including strong passwords, software updates, and antivirus solutions...",
        type: "text",
        duration: 3
      }
    ],
    quiz: {
      questions: [
        {
          id: 1,
          question: "What is the first line of defense against cyber threats?",
          options: ["Antivirus software", "Strong passwords", "Firewall", "All of the above"],
          correctAnswer: 3,
          explanation: "All of these are important first lines of defense against cyber threats."
        },
        {
          id: 2,
          question: "How often should you update your software?",
          options: ["Never", "Once a year", "When prompted or automatically", "Only when it breaks"],
          correctAnswer: 2,
          explanation: "Software should be updated regularly when prompted or set to automatic updates to patch security vulnerabilities."
        }
      ]
    }
  },
  {
    id: 2,
    title: "Phishing Awareness",
    description: "Identify and prevent phishing attacks through real-world examples and interactive scenarios.",
    estimatedTime: 7,
    difficulty: "Beginner",
    category: "Email Security",
    color: "red",
    lessons: [
      {
        id: 1,
        title: "What is Phishing?",
        content: "Phishing is a type of social engineering attack where criminals impersonate legitimate organizations...",
        type: "text",
        duration: 2
      },
      {
        id: 2,
        title: "Identifying Phishing Emails",
        content: "Learn to spot the warning signs of phishing emails including suspicious links, urgency tactics...",
        type: "text",
        duration: 3
      },
      {
        id: 3,
        title: "What to Do if Targeted",
        content: "Step-by-step guide on how to respond if you receive a phishing email or suspect you've been targeted...",
        type: "text",
        duration: 2
      }
    ],
    quiz: {
      questions: [
        {
          id: 1,
          question: "Which of these is a common sign of a phishing email?",
          options: ["Generic greeting", "Urgent action required", "Suspicious links", "All of the above"],
          correctAnswer: 3,
          explanation: "All of these are red flags that may indicate a phishing attempt."
        }
      ]
    }
  },
  {
    id: 3,
    title: "Incident Response",
    description: "Learn how to respond effectively to security incidents and minimize damage to your organization.",
    estimatedTime: 15,
    difficulty: "Intermediate",
    category: "Incident Management",
    color: "green",
    lessons: [
      {
        id: 1,
        title: "Incident Response Framework",
        content: "Understanding the basic framework for incident response including preparation, detection, analysis...",
        type: "text",
        duration: 5
      },
      {
        id: 2,
        title: "Initial Response Steps",
        content: "What to do immediately when a security incident is detected or suspected...",
        type: "text",
        duration: 5
      },
      {
        id: 3,
        title: "Documentation and Recovery",
        content: "Proper documentation procedures and steps for recovery and lessons learned...",
        type: "text",
        duration: 5
      }
    ],
    quiz: {
      questions: [
        {
          id: 1,
          question: "Which of these is a common sign of a phishing email?",
          options: ["Generic greeting", "Urgent action required", "Suspicious links", "All of the above"],
          correctAnswer: 3,
          explanation: "All of these are red flags that may indicate a phishing attempt."
        }
      ]
    }
  },
  {
     id: 4,
     title: "Is this email phishing or legitimate?",
     description: "An interactive version of phishing awareness with an image to point out what is real and additional questions",
     estimatedTime: 15,
     difficulty: "Beginner",
     category: "Email Security",
     color: "purple",

     lessons: [
    {
      id: 1,
      title: "What is Phishing?",
      type: "markdown",
      file: "lessons-context/lesson-1-what-is-phishing.js",
      duration: 4
    },
    {
      id: 2,
      title: "Common Phishing Tactics",
      type: "markdown",
      file: "lessons-context/lesson-2-common-tactics.js",
      duration: 3
    },
    {
      id: 3,
      title: "How to Spot Phishing Emails",
      type: "markdown",
      file: "lessons-context/lesson-3-spotting-phishing.js",
      duration: 3
    }
  ],

     slideFlow: [
       {
         id: 1,
         type: "fill-blank",
         question: "Phishing emails often create a sense of _____ to trick you.",
         correctAnswer: "urgency"
       },
       {
         id: 2,
         type: "quiz",
         question: "Which of the following is a red flag for phishing?",
         options: [
           "Personalized greeting",
           "Urgent request for credentials",
           "Message from a known sender"
	 ],
         correctAnswer: 1
       },

        // Slide 3: Phishing Image Quiz (NEW - appears after fill-blank and MCQ)
       {
          id: 3, 
          type: "phishing-images",
          totalImages: 7
      },

       {
         id: 4,
         type: "result",
         message: "You completed the interactive phishing images and questions module!"
       }
     ],
     
    
     quiz: {
       questions: [
         {
           id: 1,
           question: "Which of these is a common sign of a phishing email?",
           options: [
             "Generic greeting",
             "Urgent action required",
             "Suspicious links",
             "All of the above"
           ],
           correctAnswer: 1,
           explanation:
             "All of these are red flags that may indicate a phishing attempt, however the best answer is the urgent action required as it is most common."
         },
         {
           id: 2,
           question: "Which of the following is a red flag for phishing?",
           options: [
           "Personalized greeting",
           "Urgent request for credentials",
           "Message from a known sender"
	 ],
         correctAnswer: 1
         }

       ]
     }

  },

  {
      id: 5,
      title: "Social Engineering Awareness",
      description: "Recognize manipulation techniques used by attackers to exploit human trust.",
      estimatedTime: 8,
      difficulty: "Intermediate",
      category: "Human Factors",
      color: "orange",

      slideFlow: [
          { id: 1, type: "intro" },
          {
            id: 2,
            type: "se-fill-blank",
            question: "Social engineering relies heavily on exploiting human ______.",
            correctAnswer: "trust"
          },
          {
            id: 3,
            type: "se-quiz",
            question: "What is the main goal of social engineering attacks?",
            options: [
                "To exploit software vulnerabilities",
                "To manipulate people into revealing information",
                "To steal credit card details directly",
                "To infect systems with viruses"
            ],
            correctAnswer: 1
          },
          {
            id: 4,
            type: "se-quiz",
            question: "Which of the following is a social engineering technique?",
            options: [
                "Phishing",
                "Brute-force password guessing",
                "Malware injection",
                "SQL injection"
            ],
            correctAnswer: 0
          },
          { id: 5, type: "se-result" }

      ],

      lessons: [
          {
        id: 1,
        title: "What is Social Engineering?",
        type: "markdown",
        file: "lessons-context/lesson-se-1-what-is-se.js",
        duration: 4
      },
      {
        id: 2,
        title: "6 Deadly Manipulation Tactics",
        type: "markdown",
        file: "lessons-context/lesson-se-2-common-tactics.js",
        duration: 3
      },
      {
        id: 3,
        title: "How to Defend Yourself",
        type: "markdown",
        file: "lessons-context/lesson-se-3-how-to-defend.js",
        duration: 3
      }
      ],

      quiz: {
          questions: [
              {
                id: 1,
                question: "What's the goal of social engineering?",
                options: [
                    "Exploit software",
                    "Manipulate people into revealing confidential information",
                    "Encrypt sensitive files"
                ],
                correctAnswer: 1
              }
          ]
      }

  },

  {
      id: 6,
      title: "Password Security & Authentication",
      description: "Learn best practices for creating and managing secure passwords, and understand authentication risks.",
      estimatedTime: 10,
      difficulty: "Intermediate",
      category: "Account Security",
      color: "darkblue",

          lessons: [
      {
        id: 1,
        title: "Why Passwords Still Matter",
        type: "markdown",
        file: "lessons-context/lesson-pw-1-why-passwords-matter.js",
        duration: 4
      },
      {
        id: 2,
        title: "Create Unbreakable Passwords",
        type: "markdown",
        file: "lessons-context/lesson-pw-2-create-strong-passwords.js",
        duration: 3
      },
      {
        id: 3,
        title: "MFA & The Future of Login",
        type: "markdown",
        file: "lessons-context/lesson-pw-3-mfa-and-beyond.js",
        duration: 3
      }
    ],

      slideFlow: [
          { id: 1, type: "password-intro" },
          {
            id: 2,
            type: "password-quiz",
            question: "Which of these is an example of a strong password?",
            options: [
            "Password123",
            "P@ssw0rd!",
            "c@tlover2023",
            "T!m3_4_S3cur!ty!"
            ],
            correctAnswer: 3
          },
          {
            id: 3,
            type: "password-fillblank",
            question: "Passwords that include numbers, letters and ______ are stronger.",
            correctAnswer: "symbols"
            },
          { id: 4, type: "password-scenario" },
          { id: 5, type: "password-result" }
      ],

      quiz: {
          questions: [
              {
                id: 1,
                question: "Why should you avoid using the same password across sites?",
                options: [
                "It's inconvenient",
                "It increases risk if one site is hacked",
                "Websites may block you",
                "It slows logins"
                ],
                correctAnswer: 1
              },
              {
                id: 2,
                question: "Which of these improves password security?",
                options: [
                "Adding MFA",
                "Using short passwords",
                "Sharing credentials",
                "Writing passwords down"
                ],
                correctAnswer: 0
              },
              {
                id: 3,
                question: "What is the recommended minimum password length?",
                options: ["6", "8", "12", "4"],
                correctAnswer: 2
              }
          ]
      }
  }
];

// Color mapping for module cards (matches reference image)
const COLOR_THEMES = {
  blue: {
    bg: "bg-blue-500",
    hover: "hover:bg-blue-600",
    text: "text-blue-100"
  },
  red: {
    bg: "bg-red-500", 
    hover: "hover:bg-red-600",
    text: "text-red-100"
  },
  green: {
    bg: "bg-green-500",
    hover: "hover:bg-green-600", 
    text: "text-green-100"
  },
  orange: {
    bg: "bg-orange-500",
    hover: "hover:bg-orange-600",
    text: "text-orange-100"
  },
  purple: {
    bg: "bg-purple-500",
    hover: "hover:bg-purple-600",
    text: "text-purple-100"
  },
  yellow: {
    bg: "bg-yellow-500",
    hover: "hover:bg-yellow-600",
    text: "text-yellow-100"
  },
  darkblue: {
    bg: "bg-blue-800",
    hover: "hover:bg-blue-900",
    text: "text-blue-100"
  },
  teal: {
    bg: "bg-teal-500",
    hover: "hover:bg-teal-600",
    text: "text-teal-100"
  }
};

/**
 * Get all training modules
 * @returns {Array} Array of module objects
 */
export const getModules = () => {
  return MOCK_MODULES.map(module => ({
    ...module,
    colorTheme: COLOR_THEMES[module.color] || COLOR_THEMES.blue
  }));
};

/**
 * Get a specific module by ID
 * @param {number|string} id - Module ID
 * @returns {Object|null} Module object or null if not found
 */
export const getModule = (id) => {
  const module = MOCK_MODULES.find(m => m.id === parseInt(id));
  if (!module) return null;
  
  return {
    ...module,
    colorTheme: COLOR_THEMES[module.color] || COLOR_THEMES.blue
  };
};

/**
 * Save user progress for a module
 * @param {string} userId - User ID
 * @param {number} moduleId - Module ID
 * @param {Object} progress - Progress object
 */
export const saveProgress = (userId, moduleId, progress) => {
  try {
    const key = `training_progress_${userId}`;
    const existingProgress = JSON.parse(localStorage.getItem(key) || '{}');
    
    existingProgress[moduleId] = {
      ...progress,
      lastUpdated: new Date().toISOString()
    };
    
    localStorage.setItem(key, JSON.stringify(existingProgress));
  } catch (error) {
    console.error('Failed to save training progress:', error);
  }
};

/**
 * Get user progress for all modules or a specific module
 * @param {string} userId - User ID 
 * @param {number} [moduleId] - Optional module ID to get specific progress
 * @returns {Object} Progress object(s)
 */
export const getProgress = (userId, moduleId = null) => {
  try {
    const key = `training_progress_${userId}`;
    const progress = JSON.parse(localStorage.getItem(key) || '{}');
    
    if (moduleId) {
      return progress[moduleId] || {
        completed: false,
        lessonsCompleted: [],
        quizScore: null,
        startedAt: null,
        completedAt: null
      };
    }
    
    return progress;
  } catch (error) {
    console.error('Failed to get training progress:', error);
    return moduleId ? {
      completed: false,
      lessonsCompleted: [],
      quizScore: null,
      startedAt: null,
      completedAt: null
    } : {};
  }
};

/**
 * Mark a lesson as completed
 * @param {string} userId - User ID
 * @param {number} moduleId - Module ID
 * @param {number} lessonId - Lesson ID
 */
export const markLessonComplete = (userId, moduleId, lessonId) => {
  const currentProgress = getProgress(userId, moduleId);
  const lessonsCompleted = [...(currentProgress.lessonsCompleted || [])];
  
  if (!lessonsCompleted.includes(lessonId)) {
    lessonsCompleted.push(lessonId);
  }
  
  const module = getModule(moduleId);
  const isModuleComplete = module && lessonsCompleted.length === module.lessons.length && currentProgress.quizScore !== null;
  
  saveProgress(userId, moduleId, {
    ...currentProgress,
    lessonsCompleted,
    completed: isModuleComplete,
    startedAt: currentProgress.startedAt || new Date().toISOString(),
    completedAt: isModuleComplete ? new Date().toISOString() : currentProgress.completedAt
  });
};

/**
 * Save quiz results
 * @param {string} userId - User ID
 * @param {number} moduleId - Module ID  
 * @param {Object} quizResults - Quiz results object
 */
export const saveQuizResults = (userId, moduleId, quizResults) => {
  const currentProgress = getProgress(userId, moduleId);
  const module = getModule(moduleId);
  const allLessonsComplete = module && (currentProgress.lessonsCompleted || []).length === module.lessons.length;
  const isModuleComplete = allLessonsComplete && quizResults.score !== null;
  
  saveProgress(userId, moduleId, {
    ...currentProgress,
    quizScore: quizResults.score,
    quizAnswers: quizResults.answers,
    completed: isModuleComplete,
    startedAt: currentProgress.startedAt || new Date().toISOString(),
    completedAt: isModuleComplete ? new Date().toISOString() : currentProgress.completedAt
  });
};

export { COLOR_THEMES };

// Export service object for easier imports
export const trainingModulesService = {
  getModules,
  getModule,
  saveProgress,
  getProgress,
  markLessonComplete,
  saveQuizResults
}; 