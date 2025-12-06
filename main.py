import os
import datetime
import storage
import profiles
import workouts
import nutrition
import metrics

DATA_DIR = 'data'
BACKUP_DIR = 'backup'

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_valid_date(prompt):
    while True:
        date_str = input(prompt)
        try:
            datetime.datetime.strptime(date_str, '%Y-%m-%d')
            return date_str
        except ValueError:
            print("Invalid format. Please use YYYY-MM-DD.")

def get_valid_number(prompt):
    while True:
        num_str = input(prompt)
        try:
            return float(num_str)
        except ValueError:
            print("Invalid input. Please enter a number.")

def main_menu(users, workouts_list, meals, metrics_list, current_user):
    while True:
        print(f"\n--- Welcome, {current_user['name']} ---")
        print("1. Log Workout")
        print("2. Log Meal")
        print("3. Log Metric (Weight/Sleep)")
        print("4. View Progress")
        print("5. Update Goals")
        print("6. Save & Logout")
        
        choice = input("Select an option: ")
        
        if choice == '1':
            print("\n--- Log Workout ---")
            date = get_valid_date("Date (YYYY-MM-DD): ")
            w_type = input("Type (e.g., Run, Gym): ")
            duration = get_valid_number("Duration (minutes): ")
            calories = get_valid_number("Calories burned: ")
            notes = input("Notes: ")
            
            workout_data = {
                'user_id': current_user['email'],
                'date': date,
                'type': w_type,
                'duration': duration,
                'calories': calories,
                'notes': notes
            }
            workouts.log_workout(workouts_list, workout_data)
            print("Workout logged!")
            
        elif choice == '2':
            print("\n--- Log Meal ---")
            date = get_valid_date("Date (YYYY-MM-DD): ")
            meal_type = input("Meal Type (Breakfast, Lunch, Dinner, Snack): ")
            food_item = input("Food Item: ")
            calories = get_valid_number("Calories: ")
            
            meal_data = {
                'user_id': current_user['email'],
                'date': date,
                'meal_type': meal_type,
                'food_item': food_item,
                'calories': calories
            }
            nutrition.log_meal(meals, meal_data)
            print("Meal logged!")
            
        elif choice == '3':
            print("\n--- Log Metric ---")
            date = get_valid_date("Date (YYYY-MM-DD): ")
            m_type = input("Metric Type (weight, sleep): ")
            value = get_valid_number("Value: ")
            
            metric_data = {
                'user_id': current_user['email'],
                'date': date,
                'type': m_type,
                'value': value
            }
            metrics.log_metric(metrics_list, metric_data)
            print("Metric logged!")
            
        elif choice == '4':
            print("\n--- View Progress ---")
            print("1. Weekly Workout Summary")
            print("2. Daily Calorie Summary")
            print("3. Goal Progress")
            print("4. Personal Records")
            print("5. Metric Chart")
            sub_choice = input("Select: ")
            
            if sub_choice == '1':
                start_date = get_valid_date("Week Start Date (YYYY-MM-DD): ")
                summary = workouts.weekly_workout_summary(workouts_list, current_user['email'], start_date)
                print(f"Workouts: {summary['workout_count']}, Duration: {summary['total_duration']} min, Calories: {summary['total_calories']}")
                
            elif sub_choice == '2':
                date = get_valid_date("Date (YYYY-MM-DD): ")
                cals = nutrition.daily_calorie_summary(meals, current_user['email'], date)
                print(f"Total Calories for {date}: {cals}")
                
            elif sub_choice == '3':
                progress = metrics.goal_progress(users, metrics_list, current_user['email'])
                for k, v in progress.items():
                    print(f"{k}: {v}")
                    
            elif sub_choice == '4':
                prs = workouts.personal_records(workouts_list, current_user['email'])
                print("Max Duration per Type:")
                for k, v in prs.items():
                    print(f"{k}: {v} min")
                    
            elif sub_choice == '5':
                m_type = input("Metric Type to chart (weight, sleep): ")
                values = []
                for m in metrics_list:
                    if m.get('user_id') == current_user['email'] and m.get('type') == m_type:
                        values.append(float(m['value']))
                metrics.generate_ascii_chart(values)
                
        elif choice == '5':
            print("\n--- Update Goals ---")
            g_type = input("Goal Type (weight, calories): ")
            g_value = get_valid_number("Target Value: ")
            profiles.update_goal(users, current_user['email'], {g_type: g_value})
            print("Goal updated!")
            
        elif choice == '6':
            storage.save_state(DATA_DIR, users, workouts_list, meals, metrics_list)
            print("Data saved. Logging out...")
            break
        else:
            print("Invalid option.")

def main():
    users, workouts_list, meals, metrics_list = storage.load_state(DATA_DIR)
    
    while True:
        print("\n=== Personal Fitness Tracker ===")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        
        choice = input("Select an option: ")
        
        if choice == '1':
            email = input("Email: ")
            pin = input("PIN: ")
            user = profiles.authenticate_user(users, email, pin)
            if user:
                main_menu(users, workouts_list, meals, metrics_list, user)
            else:
                print("Invalid credentials.")
                
        elif choice == '2':
            print("\n--- Register ---")
            name = input("Name: ")
            email = input("Email: ")
            pin = input("PIN: ")
            
            new_user = {
                'name': name,
                'email': email,
                'pin': pin
            }
            
            if profiles.register_user(users, new_user):
                print("Registration successful! Please login.")
                storage.save_state(DATA_DIR, users, workouts_list, meals, metrics_list)
            else:
                print("Email already registered.")
                
        elif choice == '3':
            storage.save_state(DATA_DIR, users, workouts_list, meals, metrics_list)
            print("Goodbye!")
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    main()
