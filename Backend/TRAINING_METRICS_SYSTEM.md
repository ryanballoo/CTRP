# Training Metrics System

## Overview
This system replaces the randomly seeded training data with real metrics based on actual user interactions with training modules and quizzes.

## Key Components

### 1. Training Metrics Model (`database/models/training_metrics/training_metrics.py`)
- Tracks real training data for each user
- Stores metrics like missed trainings, quiz results, completion times
- Automatically calculates derived metrics like click-through rate

### 2. Quiz API (`quiz/views.py`)
- `POST /api/quiz/submit/` - Submit quiz results
- `GET /api/quiz/results/` - Get user's quiz history
- `GET /api/quiz/stats/` - Get comprehensive training statistics

### 3. Scheduled Tasks (`tasks/training_tasks.py`)
- **Missed Training Check** (hourly) - Marks trainings as missed after 48 hours
- **Metrics Sync** (daily) - Syncs metrics to main users collection
- **Days Update** (daily) - Updates days since last training

## Tracked Metrics

### Real-time Metrics
1. **missed_trainings** - Incremented when training assignment exceeds 48 hours without completion
2. **days_since_last_training** - Days since user was last assigned training (0 if never assigned)
3. **click_through_rate** - Calculated from average quiz completion time (faster = higher rate)
4. **no_of_failed_quizzes** - Incremented each time user fails a quiz (including retakes)
5. **no_of_quizzes_passed** - Incremented each time user passes a quiz

### Derived Metrics
- **avg_quiz_completion_time** - Average time to complete quizzes
- **total_quiz_attempts** - Total number of quiz attempts
- **completion_rate** - Percentage of assigned trainings completed

## API Usage

### Submit Quiz Result
```javascript
POST /api/quiz/submit/
{
  "quizId": "quiz-1",
  "moduleId": "module-1", 
  "score": 8,
  "totalQuestions": 10,
  "completionTime": 120, // seconds
  "answers": [...]
}
```

### Get Training Statistics
```javascript
GET /api/quiz/stats/
// Returns comprehensive training stats for current user
```

## Business Logic

### Training Assignment Flow
1. Admin assigns training → `update_training_assigned()` called
2. User completes quiz → `update_quiz_result()` called
3. If quiz passed (≥70%) → Training marked as "COMPLETED"
4. If 48 hours pass without completion → Training marked as "MISSED"

### Missed Training Detection
- Runs every hour via Celery task
- Checks for assignments with status "ASSIGNED" older than 48 hours
- Marks them as "MISSED" and increments user's missed_trainings count

### Click-Through Rate Calculation
- Based on average quiz completion time
- Formula: `max(0, min(1, (300 - avg_time) / 270))`
- 30 seconds = 1.0 (fast), 300 seconds = 0.0 (slow)

## Setup Instructions

### 1. Initialize System
```bash
cd Backend
python initialize_training_metrics.py
```

### 2. Start Celery Services
```bash
# Start Celery worker
celery -A Backend worker --loglevel=info

# Start Celery beat scheduler
celery -A Backend beat --loglevel=info
```

### 3. Test System
```bash
python test_training_metrics.py
```

## Database Collections

### training_metrics
- Stores detailed metrics for each user
- Updated in real-time as users interact with system

### quiz_results
- Stores individual quiz attempt results
- Used for detailed analytics and reporting

### training_assignments
- Tracks training assignments and their status
- Status: "ASSIGNED" → "COMPLETED" or "MISSED"

## Migration from Random Data

The system includes migration scripts to:
1. Initialize metrics collection for existing users
2. Preserve existing random data as baseline
3. Gradually replace with real data as users interact

## Monitoring

### Key Metrics to Monitor
- Training completion rates
- Average quiz scores
- Time to complete trainings
- Missed training trends

### Celery Task Status
- Check Celery logs for task execution
- Monitor Redis for task queues
- Verify daily/hourly task completion

## Future Enhancements

1. **Advanced Analytics** - Trend analysis, predictive modeling
2. **Personalized Recommendations** - Based on user performance
3. **Gamification** - Points, badges, leaderboards
4. **Integration** - Connect with external learning management systems