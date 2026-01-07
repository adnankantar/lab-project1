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

def get_valid_date(prompt, allow_future=False):
    while True:
        date_str = input(prompt)
        try:
            date_obj = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
            if not allow_future and date_obj > datetime.date.today():
                print("Future dates are not allowed.")
                continue
            return date_str
        except ValueError:
            print("Invalid format. Please use YYYY-MM-DD.")

def get_valid_number(prompt, min_val=0):
    while True:
        num_str = input(prompt)
        try:
            val = float(num_str)
            if val <= min_val and min_val is not None:
                print(f"Value must be greater than {min_val}.")
                continue
            return val
        except ValueError:
            print("Invalid input. Please enter a number.")

def check_reminders(user, workouts_list):
    user_workouts = [w for w in workouts_list if w['user_id'] == user['email']]
    if not user_workouts:
        print("Tip: Start logging your first workout today!")
        return

    latest_date_str = max(w['date'] for w in user_workouts)
    latest_date = datetime.datetime.strptime(latest_date_str, '%Y-%m-%d').date()
    days_diff = (datetime.date.today() - latest_date).days
    
    if days_diff >= 3:
        print(f"Reminder: No workout recorded for {days_diff} days. Time to move!")

def dashboard(user, workouts_list, meals, metrics_list):
    print(f"\n--- Dashboard ({datetime.date.today()}) ---")
    
    today = datetime.date.today().strftime('%Y-%m-%d')
    cals = nutrition.daily_calorie_summary(meals, user['email'], today)
    print(f"Today's Calories: {cals['total_calories']}")
    
    print("\n--- Goal Progress ---")
    progress = metrics.goal_progress([user], metrics_list, user['email'])
    if "Error" in progress:
        print("No goals set.")
    else:
        for k, v in progress.items():
            print(f"- {k}: {v}")
    
    print("\n--- Alerts ---")
    check_reminders(user, workouts_list)
    print("--------------------------------")

def delete_item_menu(users, workouts_list, meals, metrics_list, current_user):
    print("\n--- Delete Data ---")
    print("1. Delete Workout")
    print("2. Delete Meal")
    print("3. Back")
    
    choice = input("Select: ")
    if choice == '1':
        user_workouts = [w for w in workouts_list if w['user_id'] == current_user['email']]
        if not user_workouts:
            print("No workouts to delete.")
            return False
            
        print("Recent Workouts:")
        for w in user_workouts[-5:]:
            print(f"ID: {w['id']} | Date: {w['date']} | Type: {w['type']}")
            
        w_id = input("Enter Workout ID to delete: ")
        if input(f"Are you sure you want to delete workout {w_id}? (y/n): ").lower() == 'y':
            if workouts.delete_workout(workouts_list, w_id):
                print("Workout deleted.")
                return True
            else:
                print("Workout not found.")
    
    elif choice == '2':
        user_meals = [m for m in meals if m['user_id'] == current_user['email']]
        if not user_meals:
            print("No meals to delete.")
            return False

        print("Recent Meals:")
        for m in user_meals[-5:]:
            print(f"ID: {m['id']} | Date: {m['date']} | Type: {m.get('meal_type')} | Food: {m.get('food_item')}")
            
        m_id = input("Enter Meal ID to delete: ")
        if input(f"Are you sure you want to delete meal {m_id}? (y/n): ").lower() == 'y':
            if nutrition.delete_meal(meals, m_id):
                print("Meal deleted.")
                return True
            else:
                print("Meal not found.")
                
    return False

def main_menu(users, workouts_list, meals, metrics_list, current_user):
    unsaved_changes = False
    
    while True:
        print(f"\nWelcome, {current_user['name']}")
        dashboard(current_user, workouts_list, meals, metrics_list)
        
        if unsaved_changes:
            print("\n[!] You have unsaved changes.")

        print("\n1. Log Workout")
        print("2. Log Meal")
        print("3. Log Metric (Weight/Sleep)")
        print("4. View Progress")
        print("5. Update Goals")
        print("6. Delete Data")
        print("7. Save Data")
        print("8. Restore Data")
        print("9. Logout / Exit")
        
        choice = input("\nSelect an option: ")
        
        if choice == '1':
            print("\n--- Log Workout ---")
            date = get_valid_date("Date (YYYY-MM-DD): ", allow_future=False)
            w_type = input("Type (e.g., Run, Gym): ")
            duration = get_valid_number("Duration (minutes): ", min_val=0)
            calories = get_valid_number("Calories burned: ", min_val=0)
            notes = input("Notes: ")
            
            workout_data = {
                'user_id': current_user['email'],
                'date': date,
                'type': w_type,
                'duration': duration,
                'calories': calories,
                'notes': notes
            }
            if workouts.log_workout(workouts_list, workout_data):
                print("Workout logged!")
                unsaved_changes = True
            else:
                print("Error: Duplicate workout detected or invalid data.")
            
        elif choice == '2':
            print("\n--- Log Meal ---")
            date = get_valid_date("Date (YYYY-MM-DD): ", allow_future=False)
            meal_type = input("Meal Type (Breakfast, Lunch, Dinner, Snack): ")
            food_item = input("Food Item: ")
            calories = get_valid_number("Calories: ", min_val=0)
            
            meal_data = {
                'user_id': current_user['email'],
                'date': date,
                'meal_type': meal_type,
                'food_item': food_item,
                'calories': calories
            }
            if nutrition.log_meal(meals, meal_data):
                print("Meal logged!")
                unsaved_changes = True
            else:
                print("Error: Duplicate meal detected or invalid data.")
            
        elif choice == '3':
            print("\n--- Log Metric ---")
            date = get_valid_date("Date (YYYY-MM-DD): ", allow_future=False)
            m_type = input("Metric Type (weight, sleep): ")
            value = get_valid_number("Value: ", min_val=0)
            
            metric_data = {
                'user_id': current_user['email'],
                'date': date,
                'type': m_type,
                'value': value
            }
            if metrics.log_metric(metrics_list, metric_data):
                print("Metric logged!")
                unsaved_changes = True
            else:
                print("Error: Duplicate metric detected or invalid data.")
            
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
                print(f"Total Calories for {date}: {cals['total_calories']}")
                
            elif sub_choice == '3':
                progress = metrics.goal_progress([current_user], metrics_list, current_user['email'])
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
                print(metrics.generate_ascii_chart(values))
                
        elif choice == '5':
            print("\n--- Update Goals ---")
            g_type = input("Goal Type (weight, calories, steps): ")
            g_value = get_valid_number("Target Value: ", min_val=0)
            profiles.update_goal(users, current_user['email'], {g_type: g_value})
            print("Goal updated!")
            unsaved_changes = True

        elif choice == '6':
            if delete_item_menu(users, workouts_list, meals, metrics_list, current_user):
                unsaved_changes = True
            
        elif choice == '7':
            # Auto-backup before saving
            storage.backup_state(DATA_DIR, BACKUP_DIR)
            storage.save_state(DATA_DIR, users, workouts_list, meals, metrics_list)
            print("Data saved successfully (Backup created).")
            unsaved_changes = False
            
        elif choice == '8':
            confirm = input("Are you sure you want to restore from backup? This will overwrite current data. (y/n): ")
            if confirm.lower() == 'y':
                if storage.restore_state(DATA_DIR, BACKUP_DIR):
                    print("Data restored successfully. Reloading...")
                    # Reload data into memory variables
                    # Note: Since lists are passed by reference, assigning new [] breaks reference in main loop
                    # We have to clear and extend or re-return.
                    # Given 'main_menu' structure, simply returning to main() or refetching is trickier.
                    # Best approach for simple app: break and return to main logic or re-load in place.
                    new_users, new_w, new_m, new_met = storage.load_state(DATA_DIR)
                    
                    # Update lists in place
                    users.clear()
                    users.extend(new_users)
                    
                    workouts_list.clear()
                    workouts_list.extend(new_w)
                    
                    meals.clear()
                    meals.extend(new_m)
                    
                    metrics_list.clear()
                    metrics_list.extend(new_met)
                    
                    unsaved_changes = False
                else:
                    print("Restore failed.")

        elif choice == '9':
            if unsaved_changes:
                confirm = input("You have unsaved changes. Are you sure you want to exit without saving? (y/n): ")
                if confirm.lower() != 'y':
                    continue
            print("Logging out...")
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
            print("Goodbye!")
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    main()
