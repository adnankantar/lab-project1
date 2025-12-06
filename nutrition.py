def log_meal(meals, meal_data):
    meals.append(meal_data)

def daily_calorie_summary(meals, user_id, date):
    total_calories = 0
    
    for meal in meals:
        if meal.get('user_id') == user_id and meal.get('date') == date:
            total_calories += float(meal.get('calories', 0))
            
    return total_calories
