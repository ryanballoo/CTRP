from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
from database.models.mongoConnection import db
from middleware.auth_middleware.auth_middleware import CustomJWTAuthentication
from rest_framework.permissions import IsAuthenticated

# Training modules data
TRAINING_MODULES = [
    {
        "id": 1,
        "title": "Cybersecurity Basics",
        "description": "Learn the fundamental concepts of cybersecurity, including common threats and basic protection measures.",
        "estimatedTime": 10,
        "difficulty": "Beginner",
        "category": "Security Fundamentals",
        "color": "blue",
        "lessons": [
            {
                "id": 1,
                "title": "Introduction to Cybersecurity",
                "content": "Welcome to cybersecurity basics. In this lesson, we'll explore what cybersecurity means and why it's important...",
                "type": "text",
                "duration": 3
            },
            {
                "id": 2,
                "title": "Common Threats",
                "content": "Learn about malware, viruses, and other common cyber threats that organizations face today...",
                "type": "text",
                "duration": 4
            },
            {
                "id": 3,
                "title": "Basic Protection",
                "content": "Discover essential protection measures including strong passwords, software updates, and antivirus solutions...",
                "type": "text",
                "duration": 3
            }
        ],
        "quiz": {
            "questions": [
                {
                    "id": 1,
                    "question": "What is the first line of defense against cyber threats?",
                    "options": ["Antivirus software", "Strong passwords", "Firewall", "All of the above"],
                    "correctAnswer": 3,
                    "explanation": "All of these are important first lines of defense against cyber threats."
                },
                {
                    "id": 2,
                    "question": "How often should you update your software?",
                    "options": ["Never", "Once a year", "When prompted or automatically", "Only when it breaks"],
                    "correctAnswer": 2,
                    "explanation": "Software should be updated regularly when prompted or set to automatic updates to patch security vulnerabilities."
                }
            ]
        }
    },
    {
        "id": 2,
        "title": "Phishing Awareness",
        "description": "Identify and prevent phishing attacks through real-world examples and interactive scenarios.",
        "estimatedTime": 7,
        "difficulty": "Beginner",
        "category": "Email Security",
        "color": "red",
        "lessons": [
            {
                "id": 1,
                "title": "What is Phishing?",
                "content": "Phishing is a type of social engineering attack where criminals impersonate legitimate organizations...",
                "type": "text",
                "duration": 2
            },
            {
                "id": 2,
                "title": "Identifying Phishing Emails",
                "content": "Learn to spot the warning signs of phishing emails including suspicious links, urgency tactics...",
                "type": "text",
                "duration": 3
            },
            {
                "id": 3,
                "title": "What to Do if Targeted",
                "content": "Step-by-step guide on how to respond if you receive a phishing email or suspect you've been targeted...",
                "type": "text",
                "duration": 2
            }
        ],
        "quiz": {
            "questions": [
                {
                    "id": 1,
                    "question": "Which of these is a common sign of a phishing email?",
                    "options": ["Generic greeting", "Urgent action required", "Suspicious links", "All of the above"],
                    "correctAnswer": 3,
                    "explanation": "All of these are red flags that may indicate a phishing attempt."
                }
            ]
        }
    },
    {
        "id": 3,
        "title": "Incident Response",
        "description": "Learn how to respond effectively to security incidents and minimize damage to your organization.",
        "estimatedTime": 15,
        "difficulty": "Intermediate",
        "category": "Incident Management",
        "color": "green",
        "lessons": [
            {
                "id": 1,
                "title": "Incident Response Framework",
                "content": "Understanding the basic framework for incident response including preparation, detection, analysis...",
                "type": "text",
                "duration": 5
            },
            {
                "id": 2,
                "title": "Initial Response Steps",
                "content": "What to do immediately when a security incident is detected or suspected...",
                "type": "text",
                "duration": 5
            },
            {
                "id": 3,
                "title": "Documentation and Recovery",
                "content": "Proper documentation procedures and steps for recovery and lessons learned...",
                "type": "text",
                "duration": 5
            }
        ],
        "quiz": {
            "questions": [
                {
                    "id": 1,
                    "question": "What is the first step in incident response?",
                    "options": ["Containment", "Detection", "Preparation", "Recovery"],
                    "correctAnswer": 2,
                    "explanation": "Preparation is the first step in incident response."
                }
            ]
        }
    },
    {
        "id": 4,
        "title": "Is this email phishing or legitimate?",
        "description": "An interactive version of phishing awareness with an image to point out what is real and additional questions",
        "estimatedTime": 15,
        "difficulty": "Beginner",
        "category": "Email Security",
        "color": "purple",
        "lessons": [
            {
                "id": 1,
                "title": "What is Phishing?",
                "content": "Welcome to phishing basics. In this lesson, we'll explore what phishing means and why it's important...",
                "type": "text",
                "duration": 4
            },
            {
                "id": 2,
                "title": "Common Phishing Tactics",
                "content": "Learn about common phishing tactics used by attackers...",
                "type": "text",
                "duration": 3
            },
            {
                "id": 3,
                "title": "How to Spot Phishing Emails",
                "content": "Discover how to identify phishing emails and protect yourself...",
                "type": "text",
                "duration": 3
            }
        ],
        "quiz": {
            "questions": [
                {
                    "id": 1,
                    "question": "Which of these is a common sign of a phishing email?",
                    "options": ["Generic greeting", "Urgent action required", "Suspicious links", "All of the above"],
                    "correctAnswer": 3,
                    "explanation": "All of these are red flags that may indicate a phishing attempt."
                },
                {
                    "id": 2,
                    "question": "Which of the following is a red flag for phishing?",
                    "options": ["Personalized greeting", "Urgent request for credentials", "Message from a known sender"],
                    "correctAnswer": 1,
                    "explanation": "Urgent requests for credentials are a major red flag."
                },
                {
                    "id": 3,
                    "question": "Phishing emails often create a sense of _____ to trick you.",
                    "options": [],
                    "correctAnswer": "urgency",
                    "explanation": "Phishing emails create urgency to pressure victims into quick decisions.",
                    "type": "fill-blank"
                },
                {
                    "id": 4,
                    "question": "Is this email phishing or legitimate?",
                    "options": ["Legitimate", "Phishing"],
                    "correctAnswer": 0,
                    "explanation": "This email is legitimate.",
                    "type": "image-question",
                    "imagePath": "nonphishing1.png"
                },
                {
                    "id": 5,
                    "question": "Is this email phishing or legitimate?",
                    "options": ["Legitimate", "Phishing"],
                    "correctAnswer": 0,
                    "explanation": "This email is legitimate.",
                    "type": "image-question",
                    "imagePath": "nonphishing2.png"
                },
                {
                    "id": 6,
                    "question": "Is this email phishing or legitimate?",
                    "options": ["Legitimate", "Phishing"],
                    "correctAnswer": 0,
                    "explanation": "This email is legitimate.",
                    "type": "image-question",
                    "imagePath": "nonphishing3.png"
                },
                {
                    "id": 7,
                    "question": "Is this email phishing or legitimate?",
                    "options": ["Legitimate", "Phishing"],
                    "correctAnswer": 1,
                    "explanation": "This email is phishing.",
                    "type": "image-question",
                    "imagePath": "phishing1.png"
                },
                {
                    "id": 8,
                    "question": "Is this email phishing or legitimate?",
                    "options": ["Legitimate", "Phishing"],
                    "correctAnswer": 1,
                    "explanation": "This email is phishing.",
                    "type": "image-question",
                    "imagePath": "phishing2.png"
                },
                {
                    "id": 9,
                    "question": "Is this email phishing or legitimate?",
                    "options": ["Legitimate", "Phishing"],
                    "correctAnswer": 1,
                    "explanation": "This email is phishing.",
                    "type": "image-question",
                    "imagePath": "phishing3.png"
                },
                {
                    "id": 10,
                    "question": "Is this email phishing or legitimate?",
                    "options": ["Legitimate", "Phishing"],
                    "correctAnswer": 1,
                    "explanation": "This email is phishing.",
                    "type": "image-question",
                    "imagePath": "phishing4.png"
                },

            ]
        }
    },
    {
        "id": 5,
        "title": "Social Engineering Awareness",
        "description": "Recognize manipulation techniques used by attackers to exploit human trust.",
        "estimatedTime": 8,
        "difficulty": "Intermediate",
        "category": "Human Factors",
        "color": "orange",
        "lessons": [
            {
                "id": 1,
                "title": "What is Social Engineering?",
                "content": "Social engineering is the art of manipulating people to divulge confidential information...",
                "type": "text",
                "duration": 4
            },
            {
                "id": 2,
                "title": "6 Deadly Manipulation Tactics",
                "content": "Learn about the most common manipulation tactics used by social engineers...",
                "type": "text",
                "duration": 3
            },
            {
                "id": 3,
                "title": "How to Defend Yourself",
                "content": "Discover effective strategies to protect yourself from social engineering attacks...",
                "type": "text",
                "duration": 3
            }
        ],
        "quiz": {
            "questions": [
                {
                    "id": 1,
                    "question": "What's the goal of social engineering?",
                    "options": ["Exploit software", "Manipulate people into revealing confidential information", "Encrypt sensitive files"],
                    "correctAnswer": 1,
                    "explanation": "Social engineering focuses on manipulating people rather than exploiting technical vulnerabilities."
                },
                {
                    "id": 2,
                    "question": "Social engineering relies heavily on exploiting human ______.",
                    "options": [],
                    "correctAnswer": "trust",
                    "explanation": "Social engineering attacks exploit human trust to manipulate victims.",
                    "type": "fill-blank"
                },
                {
                    "id": 3,
                    "question": "Which of the following is a social engineering technique?",
                    "options": ["Phishing", "Brute-force password guessing", "Malware injection", "SQL injection"],
                    "correctAnswer": 0,
                    "explanation": "Phishing is a classic social engineering technique that manipulates people."
                }
            ]
        }
    },
    {
        "id": 6,
        "title": "Password Security & Authentication",
        "description": "Learn best practices for creating and managing secure passwords, and understand authentication risks.",
        "estimatedTime": 10,
        "difficulty": "Intermediate",
        "category": "Account Security",
        "color": "teal",
        "lessons": [
            {
                "id": 1,
                "title": "Why Passwords Still Matter",
                "content": "Despite advances in authentication technology, passwords remain a critical security component...",
                "type": "text",
                "duration": 4
            },
            {
                "id": 2,
                "title": "Create Unbreakable Passwords",
                "content": "Learn how to create strong, memorable passwords that resist common attacks...",
                "type": "text",
                "duration": 3
            },
            {
                "id": 3,
                "title": "MFA & The Future of Login",
                "content": "Explore multi-factor authentication and emerging authentication technologies...",
                "type": "text",
                "duration": 3
            }
        ],
        "quiz": {
            "questions": [
                {
                    "id": 1,
                    "question": "Why should you avoid using the same password across sites?",
                    "options": ["It's inconvenient", "It increases risk if one site is hacked", "Websites may block you", "It slows logins"],
                    "correctAnswer": 1,
                    "explanation": "Password reuse amplifies the impact of data breaches."
                },
                {
                    "id": 2,
                    "question": "Which of these improves password security?",
                    "options": ["Adding MFA", "Using short passwords", "Sharing credentials", "Writing passwords down"],
                    "correctAnswer": 0,
                    "explanation": "Multi-factor authentication adds an extra layer of security."
                },
                {
                    "id": 3,
                    "question": "What is the recommended minimum password length?",
                    "options": ["6", "8", "12", "4"],
                    "correctAnswer": 2,
                    "explanation": "12 characters is the recommended minimum for strong passwords."
                },
                {
                    "id": 4,
                    "question": "You use the same password for your email, social media, and banking apps. One of these gets hacked. What is the best action?",
                    "options": ["Keep using the same password but add symbols", "Use a unique password for each site", "Write passwords on a sticky note", "Do nothing"],
                    "correctAnswer": 1,
                    "explanation": "Using unique passwords for each site prevents credential stuffing attacks."
                },
                {
                    "id": 5,
                    "question": "Which of these is an example of a strong password?",
                    "options": ["Password123", "P@ssw0rd!", "c@tlover2023", "T!m3_4_S3cur!ty!"],
                    "correctAnswer": 3,
                    "explanation": "Strong passwords should be long, complex, and unique."
                },
                {
                    "id": 6,
                    "question": "Passwords that include numbers, letters and ______ are stronger.",
                    "options": [],
                    "correctAnswer": "symbols",
                    "explanation": "Passwords with numbers, letters, and symbols are much stronger than simple passwords.",
                    "type": "fill-blank"
                }
            ]
        }
    }
]

# Color mapping for module cards
COLOR_THEMES = {
    "blue": {
        "bg": "bg-blue-500",
        "hover": "hover:bg-blue-600",
        "text": "text-blue-100"
    },
    "red": {
        "bg": "bg-red-500", 
        "hover": "hover:bg-red-600",
        "text": "text-red-100"
    },
    "green": {
        "bg": "bg-green-500",
        "hover": "hover:bg-green-600", 
        "text": "text-green-100"
    },
    "purple": {
        "bg": "bg-purple-500",
        "hover": "hover:bg-purple-600",
        "text": "text-purple-100"
    },
    "orange": {
        "bg": "bg-orange-500",
        "hover": "hover:bg-orange-600",
        "text": "text-orange-100"
    },
    "teal": {
        "bg": "bg-teal-500",
        "hover": "hover:bg-teal-600",
        "text": "text-teal-100"
    }
}

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_training_modules(request):
    """Get all training modules"""
    try:
        # Add color themes to modules
        modules_with_themes = []
        for module in TRAINING_MODULES:
            module_copy = module.copy()
            module_copy['colorTheme'] = COLOR_THEMES.get(module['color'], COLOR_THEMES['blue'])
            modules_with_themes.append(module_copy)
        
        return Response({
            'success': True,
            'modules': modules_with_themes
        })
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_training_module(request, module_id):
    """Get specific training module by ID"""
    try:
        module = next((m for m in TRAINING_MODULES if m['id'] == int(module_id)), None)
        if not module:
            return Response({'error': 'Module not found'}, status=404)
        
        # Add color theme
        module_copy = module.copy()
        module_copy['colorTheme'] = COLOR_THEMES.get(module['color'], COLOR_THEMES['blue'])
        
        return Response({
            'success': True,
            'module': module_copy
        })
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def mark_lesson_complete(request):
    """Mark a lesson as completed"""
    try:
        user_id = getattr(request.user, 'user_id', None) or getattr(request.user, 'userID', None)
        if not user_id:
            return Response({'error': 'User ID not found'}, status=400)
        
        module_id = request.data.get('moduleId')
        lesson_id = request.data.get('lessonId')
        
        if not module_id or not lesson_id:
            return Response({'error': 'moduleId and lessonId are required'}, status=400)
        
        # Save lesson completion
        lesson_completion = {
            "userID": user_id,
            "moduleId": int(module_id),
            "lessonId": int(lesson_id),
            "completedAt": datetime.utcnow()
        }
        
        # Update or insert lesson completion
        db["lesson_completions"].update_one(
            {"userID": user_id, "moduleId": int(module_id), "lessonId": int(lesson_id)},
            {"$set": lesson_completion},
            upsert=True
        )
        
        return Response({
            'success': True,
            'message': 'Lesson marked as complete'
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_user_progress(request, module_id=None):
    """Get user progress for modules"""
    try:
        user_id = getattr(request.user, 'user_id', None) or getattr(request.user, 'userID', None)
        if not user_id:
            return Response({'error': 'User ID not found'}, status=400)
        
        if module_id:
            # Get progress for specific module
            lesson_completions = list(db["lesson_completions"].find(
                {"userID": user_id, "moduleId": int(module_id)},
                {"_id": 0}
            ))
            
            quiz_results = list(db["quiz_results"].find(
                {"userID": user_id, "moduleId": str(module_id)},
                {"_id": 0}
            ).sort("submittedAt", -1).limit(1))
            
            return Response({
                'success': True,
                'progress': {
                    'moduleId': int(module_id),
                    'completedLessons': [lc['lessonId'] for lc in lesson_completions],
                    'quizResult': quiz_results[0] if quiz_results else None
                }
            })
        else:
            # Get progress for all modules
            lesson_completions = list(db["lesson_completions"].find(
                {"userID": user_id},
                {"_id": 0}
            ))
            
            quiz_results = list(db["quiz_results"].find(
                {"userID": user_id},
                {"_id": 0}
            ))
            
            # Group by module
            progress_by_module = {}
            for lc in lesson_completions:
                module_id = lc['moduleId']
                if module_id not in progress_by_module:
                    progress_by_module[module_id] = {'completedLessons': [], 'quizResult': None}
                progress_by_module[module_id]['completedLessons'].append(lc['lessonId'])
            
            for qr in quiz_results:
                module_id = int(qr['moduleId'])
                if module_id not in progress_by_module:
                    progress_by_module[module_id] = {'completedLessons': [], 'quizResult': None}
                if not progress_by_module[module_id]['quizResult'] or qr['submittedAt'] > progress_by_module[module_id]['quizResult']['submittedAt']:
                    progress_by_module[module_id]['quizResult'] = qr
            
            return Response({
                'success': True,
                'progress': progress_by_module
            })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def assign_training(request):
    """Assign training to user"""
    try:
        user_id = request.data.get('userId')
        module_id = request.data.get('moduleId')
        assigned_by = getattr(request.user, 'user_id', None) or getattr(request.user, 'userID', None)
        
        if not user_id or not module_id:
            return Response({'error': 'userId and moduleId are required'}, status=400)
        
        # Get module details
        module = next((m for m in TRAINING_MODULES if m['id'] == int(module_id)), None)
        if not module:
            return Response({'error': 'Module not found'}, status=404)
        
        # Create training assignment record
        assignment = {
            "assignmentID": f"ASSIGN-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}-{module_id}",
            "userID": user_id,
            "moduleId": int(module_id),
            "moduleTitle": module['title'],
            "assignedBy": assigned_by,
            "assignedAt": datetime.utcnow(),
            "status": "ASSIGNED",
            "dueDate": None  # Can be set later
        }
        
        # Save assignment to database
        db["training_assignments"].update_one(
            {"userID": user_id, "moduleId": int(module_id)},
            {"$set": assignment},
            upsert=True
        )
        
        # Trigger notification task
        from celery_app import app
        app.send_task(
            'celery_tasks.send_training_assignment_notification',
            args=[user_id, module_id, module['title'], assigned_by]
        )
        
        return Response({
            'success': True, 
            'message': f'Training module "{module["title"]}" assigned to user {user_id}',
            'assignmentId': assignment['assignmentID']
        })
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_user_assignments(request):
    """Get user training assignments"""
    try:
        return Response({'success': True, 'assignments': []})
    except Exception as e:
        return Response({'error': str(e)}, status=500)