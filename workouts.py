from datetime import datetime, timedelta

def log_workout(workouts: list, workout_data: dict) -> dict:
    if 'user_id' not in workout_data or 'date' not in workout_data:
        return {}
    
    for w in workouts:
        if (w['user_id'] == workout_data['user_id'] and 
            w['date'] == workout_data['date'] and 
            w.get('type') == workout_data.get('type')):
            return {}

    workout_id = datetime.now().strftime('%Y%m%d%H%M%S')
    count = 1
    original_id = workout_id
    while any(w['id'] == workout_id for w in workouts):
        workout_id = f"{original_id}_{count}"
        count += 1
        
    workout_data['id'] = workout_id
    workouts.append(workout_data)
    return workout_data

def update_workout(workouts: list, workout_id: str, updates: dict) -> dict:
    for workout in workouts:
        if workout['id'] == workout_id:
            workout.update(updates)
            return workout
    return {}

def delete_workout(workouts: list, workout_id: str) -> bool:
    for i, workout in enumerate(workouts):
        if workout['id'] == workout_id:
            del workouts[i]
            return True
    return False

def weekly_workout_summary(workouts: list, user_id: str, week_start: str) -> dict:
    summary = {
        'total_duration': 0.0,
        'total_calories': 0.0,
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
            except (ValueError, TypeError):
                continue

    return summary

def personal_records(workouts: list, user_id: str) -> dict:
    prs = {}
    
    for workout in workouts:
        if workout.get('user_id') == user_id:
            w_type = workout.get('type', 'Unknown')
            try:
                duration = float(workout.get('duration', 0))
                
                if w_type not in prs:
                    prs[w_type] = duration
                else:
                    if duration > prs[w_type]:
                        prs[w_type] = duration
            except (ValueError, TypeError):
                continue
                    
    return prs
