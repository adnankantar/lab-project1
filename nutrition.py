from datetime import datetime

def log_meal(meals: list, meal_data: dict) -> dict:
    if 'user_id' not in meal_data or 'date' not in meal_data:
        return {}
        
    for m in meals:
        if (m['user_id'] == meal_data['user_id'] and 
            m['date'] == meal_data['date'] and 
            m.get('meal_type') == meal_data.get('meal_type') and
            m.get('food_item') == meal_data.get('food_item')):
            return {}

    meal_id = datetime.now().strftime('%Y%m%d%H%M%S')
    count = 1
    original_id = meal_id
    while any(m['id'] == meal_id for m in meals):
        meal_id = f"{original_id}_{count}"
        count += 1
    
    meal_data['id'] = meal_id
    meals.append(meal_data)
    return meal_data

def update_meal(meals: list, meal_id: str, updates: dict) -> dict:
    for meal in meals:
        if meal['id'] == meal_id:
            meal.update(updates)
            return meal
    return {}

def delete_meal(meals: list, meal_id: str) -> bool:
    for i, meal in enumerate(meals):
        if meal['id'] == meal_id:
            del meals[i]
            return True
    return False

def daily_calorie_summary(meals: list, user_id: str, date: str) -> dict:
    total_calories = 0
    
    for meal in meals:
        if meal.get('user_id') == user_id and meal.get('date') == date:
            total_calories += float(meal.get('calories', 0))
            
    return {'total_calories': total_calories}

def macro_breakdown(meals: list, user_id: str, date_range: tuple[str, str]) -> dict:
    breakdown = {
        'protein': 0.0,
        'carbs': 0.0,
        'fats': 0.0
    }
    
    try:
        start_date = datetime.strptime(date_range[0], '%Y-%m-%d').date()
        end_date = datetime.strptime(date_range[1], '%Y-%m-%d').date()
    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD.")
        return breakdown

    for meal in meals:
        if meal.get('user_id') == user_id:
            try:
                meal_date = datetime.strptime(meal['date'], '%Y-%m-%d').date()
                if start_date <= meal_date <= end_date:
                    breakdown['protein'] += float(meal.get('protein', 0))
                    breakdown['carbs'] += float(meal.get('carbs', 0))
                    breakdown['fats'] += float(meal.get('fats', 0))
            except (ValueError, TypeError):
                continue
                
    return breakdown
