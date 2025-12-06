from datetime import datetime, timedelta

def log_workout(workouts, workout_data):
    workouts.append(workout_data)

def weekly_workout_summary(workouts, user_id, week_start):
    summary = {
        'total_duration': 0,
        'total_calories': 0,
        'workout_count': 0
    }
    
    try:
        start_date = datetime.strptime(week_start, '%Y-%m-%d').date()
        end_date = start_date + timedelta(days=6)
    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD.")
        return summary

    for workout in workouts:
        if workout.get('user_id') == user_id:
            try:
                workout_date = datetime.strptime(workout['date'], '%Y-%m-%d').date()
                if start_date <= workout_date <= end_date:
                    summary['total_duration'] += float(workout.get('duration', 0))
                    summary['total_calories'] += float(workout.get('calories', 0))
                    summary['workout_count'] += 1
            except ValueError:
                continue

    return summary

def personal_records(workouts, user_id):
    prs = {}
    
    for workout in workouts:
        if workout.get('user_id') == user_id:
            w_type = workout.get('type', 'Unknown')
            duration = float(workout.get('duration', 0))
            
            if w_type not in prs:
                prs[w_type] = duration
            else:
                if duration > prs[w_type]:
                    prs[w_type] = duration
                    
    return prs
