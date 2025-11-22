#!/usr/bin/env python
"""
Unit Tests for Quiz System
Tests quiz data structure, scoring logic, and validation
"""

import unittest
import os
import sys

# Add the Backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Training modules data from frontend
TRAINING_MODULES = [
    {
        'id': 1,
        'title': 'Cybersecurity Basics',
        'quiz': {
            'questions': [
                {
                    'id': 1,
                    'question': 'What is the first line of defense against cyber threats?',
                    'options': ['Antivirus software', 'Strong passwords', 'Firewall', 'All of the above'],
                    'correctAnswer': 3
                },
                {
                    'id': 2,
                    'question': 'How often should you update your software?',
                    'options': ['Never', 'Once a year', 'When prompted or automatically', 'Only when it breaks'],
                    'correctAnswer': 2
                }
            ]
        }
    },
    {
        'id': 2,
        'title': 'Phishing Awareness',
        'quiz': {
            'questions': [
                {
                    'id': 1,
                    'question': 'Which of these is a common sign of a phishing email?',
                    'options': ['Generic greeting', 'Urgent action required', 'Suspicious links', 'All of the above'],
                    'correctAnswer': 3
                }
            ]
        }
    }
]

class TestQuizSystem(unittest.TestCase):
    
    def test_module_structure(self):
        """Test that modules have required structure"""
        print(f"\n🧪 Testing {len(TRAINING_MODULES)} training modules...")
        for module in TRAINING_MODULES:
            print(f"  ✓ Module {module['id']}: {module['title']} - {len(module['quiz']['questions'])} questions")
            self.assertIn('id', module)
            self.assertIn('title', module)
            self.assertIn('quiz', module)
            self.assertIn('questions', module['quiz'])
            self.assertIsInstance(module['quiz']['questions'], list)
            self.assertGreater(len(module['quiz']['questions']), 0)
    
    def test_question_structure(self):
        """Test that questions have required fields"""
        print(f"\n🔍 Validating question structure...")
        for module in TRAINING_MODULES:
            for question in module['quiz']['questions']:
                correct_option = question['options'][question['correctAnswer']]
                print(f"  ✓ Q{question['id']}: {question['question'][:50]}... → {correct_option}")
                self.assertIn('id', question)
                self.assertIn('question', question)
                self.assertIn('options', question)
                self.assertIn('correctAnswer', question)
                self.assertIsInstance(question['options'], list)
                self.assertEqual(len(question['options']), 4)
                self.assertIsInstance(question['correctAnswer'], int)
                self.assertGreaterEqual(question['correctAnswer'], 0)
                self.assertLess(question['correctAnswer'], len(question['options']))
    
    def test_scoring_logic(self):
        """Test quiz scoring calculation"""
        print(f"\n📊 Testing scoring logic...")
        module = TRAINING_MODULES[0]  # Cybersecurity Basics
        questions = module['quiz']['questions']
        
        # Test perfect score
        user_answers = [3, 2]  # Both correct
        score = sum(1 for i, q in enumerate(questions) if user_answers[i] == q['correctAnswer'])
        percentage = (score / len(questions)) * 100
        print(f"  ✓ Perfect score: {user_answers} → {score}/{len(questions)} ({percentage}%)")
        self.assertEqual(score, 2)
        self.assertEqual(percentage, 100.0)
        
        # Test partial score
        user_answers = [3, 1]  # First correct, second wrong
        score = sum(1 for i, q in enumerate(questions) if user_answers[i] == q['correctAnswer'])
        percentage = (score / len(questions)) * 100
        print(f"  ✓ Partial score: {user_answers} → {score}/{len(questions)} ({percentage}%)")
        self.assertEqual(score, 1)
        self.assertEqual(percentage, 50.0)
        
        # Test zero score
        user_answers = [0, 0]  # Both wrong
        score = sum(1 for i, q in enumerate(questions) if user_answers[i] == q['correctAnswer'])
        percentage = (score / len(questions)) * 100
        print(f"  ✓ Zero score: {user_answers} → {score}/{len(questions)} ({percentage}%)")
        self.assertEqual(score, 0)
        self.assertEqual(percentage, 0.0)
    
    def test_passing_threshold(self):
        """Test passing threshold logic"""
        print(f"\n🎯 Testing passing threshold (70%)...")
        passing_threshold = 70
        
        # Test passing scores
        passing_scores = [100, 75, 70]
        for score in passing_scores:
            passed = score >= passing_threshold
            print(f"  ✓ {score}% → {'PASS' if passed else 'FAIL'}")
            self.assertTrue(passed)
        
        # Test failing scores
        failing_scores = [69, 50, 0]
        for score in failing_scores:
            passed = score >= passing_threshold
            print(f"  ✓ {score}% → {'PASS' if passed else 'FAIL'}")
            self.assertFalse(passed)
    
    def test_answer_validation(self):
        """Test answer validation logic"""
        print(f"\n✅ Testing answer validation...")
        module = TRAINING_MODULES[0]
        question = module['quiz']['questions'][0]
        
        # Valid answers
        valid_answers = [0, 1, 2, 3]
        for answer in valid_answers:
            option_text = question['options'][answer]
            print(f"  ✓ Valid answer {answer}: '{option_text}'")
            self.assertGreaterEqual(answer, 0)
            self.assertLess(answer, len(question['options']))
        
        # Invalid answers
        invalid_answers = [-1, 4, 5, None]
        for answer in invalid_answers:
            print(f"  ✓ Invalid answer: {answer}")
            if answer is not None:
                self.assertTrue(answer < 0 or answer >= len(question['options']))
    
    def test_module_retrieval(self):
        """Test module retrieval by ID"""
        print(f"\n🔎 Testing module retrieval...")
        
        # Test existing modules
        module_1 = next((m for m in TRAINING_MODULES if m['id'] == 1), None)
        print(f"  ✓ Found module 1: '{module_1['title']}'")
        self.assertIsNotNone(module_1)
        self.assertEqual(module_1['title'], 'Cybersecurity Basics')
        
        module_2 = next((m for m in TRAINING_MODULES if m['id'] == 2), None)
        print(f"  ✓ Found module 2: '{module_2['title']}'")
        self.assertIsNotNone(module_2)
        self.assertEqual(module_2['title'], 'Phishing Awareness')
        
        # Test non-existing module
        module_999 = next((m for m in TRAINING_MODULES if m['id'] == 999), None)
        print(f"  ✓ Module 999: Not found (as expected)")
        self.assertIsNone(module_999)
    
    def test_quiz_result_structure(self):
        """Test quiz result data structure"""
        print(f"\n📋 Testing quiz result structure...")
        from datetime import datetime, timezone
        
        user_id = "test-user-123"
        module_id = 1
        user_answers = [3, 2]
        
        module = next((m for m in TRAINING_MODULES if m['id'] == module_id), None)
        quiz_questions = module['quiz']['questions']
        
        score = sum(1 for i, q in enumerate(quiz_questions) if user_answers[i] == q['correctAnswer'])
        total_questions = len(quiz_questions)
        percentage = round((score / total_questions) * 100, 2)
        passed = percentage >= 70
        
        quiz_result = {
            "resultID": f"TEST-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{user_id}",
            "userID": user_id,
            "organizationID": "test-org",
            "quizId": f"module-{module_id}-quiz",
            "moduleId": str(module_id),
            "moduleTitle": module['title'],
            "score": score,
            "totalQuestions": total_questions,
            "percentage": percentage,
            "passed": passed,
            "completionTime": 60,
            "submittedAt": datetime.now(timezone.utc)
        }
        
        print(f"  ✓ Quiz Result: {score}/{total_questions} ({percentage}%) - {'PASSED' if passed else 'FAILED'}")
        print(f"  ✓ Result ID: {quiz_result['resultID']}")
        print(f"  ✓ Module: {quiz_result['moduleTitle']}")
        
        # Validate structure
        required_fields = [
            "resultID", "userID", "organizationID", "quizId", "moduleId",
            "moduleTitle", "score", "totalQuestions", "percentage", "passed",
            "completionTime", "submittedAt"
        ]
        
        for field in required_fields:
            self.assertIn(field, quiz_result)
        
        # Validate data types
        self.assertIsInstance(quiz_result["score"], int)
        self.assertIsInstance(quiz_result["totalQuestions"], int)
        self.assertIsInstance(quiz_result["percentage"], float)
        self.assertIsInstance(quiz_result["passed"], bool)
        print(f"  ✓ All {len(required_fields)} required fields present with correct types")

if __name__ == '__main__':
    print("🚀 Starting Quiz System Unit Tests")
    print("=" * 50)
    unittest.main(verbosity=2)