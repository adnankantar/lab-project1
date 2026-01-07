import os
import shutil
import profiles as p
import workouts as w
import nutrition as n
import metrics as m
import storage as s

TEST_DIR = "test_data_folder"
BACKUP_DIR = "test_backups"

def setup_test_env():
    """Creates temporary directories for testing."""
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)
    if os.path.exists(BACKUP_DIR):
        shutil.rmtree(BACKUP_DIR)
    os.makedirs(TEST_DIR)
    os.makedirs(os.path.join(TEST_DIR, 'data'))

def cleanup_test_env():
    """Removes temporary directories."""
    if os.path.exists(TEST_DIR):
        shutil.rmtree(TEST_DIR)
    if os.path.exists(BACKUP_DIR):
        shutil.rmtree(BACKUP_DIR)

def test_profiles():
    print("Testing Profiles...")
    users = []
    
    profile = {'name': 'Alice', 'email': 'alice@example.com', 'pin': '1234', 'age': 25}
    success = p.register_user(users, profile.copy())
    assert success != {}, "Registration should succeed"
    assert len(users) == 1
    
    fail = p.register_user(users, profile.copy())
    assert fail == {}, "Duplicate email should fail"
    
    user = p.authenticate_user(users, 'alice@example.com', '1234')
    assert user is not None, "Authentication should succeed"
    assert user['name'] == 'Alice'
    
    fail_auth = p.authenticate_user(users, 'alice@example.com', '0000')
    assert fail_auth is None, "Wrong PIN should fail"
    
    p.update_goal(users, 'alice@example.com', {'weight': 60.0})
    assert users[0]['goals']['weight'] == 60.0
    print("  Profiles Tests Passed")
    return users

def test_workouts(users_list):
    print("Testing Workouts...")
    user_email = users_list[0]['email']
    my_workouts = []
    
    w_data = {
        'user_id': user_email,
        'date': '2023-01-01',
        'type': 'Running',
        'duration': 30,
        'calories': 300,
        'notes': 'Morning run'
    }
    w.log_workout(my_workouts, w_data.copy())
    assert len(my_workouts) == 1
    assert 'id' in my_workouts[0]
    
    w_data_2 = w_data.copy()
    w_data_2['date'] = '2023-01-02'
    w_data_2['duration'] = 45
    w.log_workout(my_workouts, w_data_2)
    
    prs = w.personal_records(my_workouts, user_email)
    assert prs['Running'] == 45.0, "PR should be the max duration"
    
    summary = w.weekly_workout_summary(my_workouts, user_email, '2023-01-01')
    assert summary['workout_count'] == 2
    assert summary['total_duration'] == 75.0
    
    wid = my_workouts[0]['id']
    w.delete_workout(my_workouts, wid)
    assert len(my_workouts) == 1
    print("  Workouts Tests Passed")
    return my_workouts

def test_nutrition(users_list):
    print("Testing Nutrition...")
    user_email = users_list[0]['email']
    my_meals = []
    
    meal = {
        'user_id': user_email,
        'date': '2023-01-01',
        'meal_type': 'Breakfast',
        'food_item': 'Oatmeal',
        'calories': 300,
        'protein': 10,
        'carbs': 50,
        'fats': 5
    }
    n.log_meal(my_meals, meal.copy())
    assert len(my_meals) == 1
    
    meal2 = meal.copy()
    meal2['meal_type'] = 'Lunch'
    meal2['calories'] = 500
    n.log_meal(my_meals, meal2)
    
    summary = n.daily_calorie_summary(my_meals, user_email, '2023-01-01')
    assert summary['total_calories'] == 800.0
    
    breakdown = n.macro_breakdown(my_meals, user_email, ('2023-01-01', '2023-01-01'))
    assert breakdown['protein'] == 20.0
    print("  Nutrition Tests Passed")
    return my_meals

def test_metrics(users_list):
    print("Testing Metrics...")
    user_email = users_list[0]['email']
    my_metrics = []
    
    p.update_goal(users_list, user_email, {'weight': 60.0})
    
    met = {
        'user_id': user_email,
        'date': '2023-01-01',
        'type': 'weight',
        'value': 65.0
    }
    m.log_metric(my_metrics, met.copy())
    
    progress = m.goal_progress(users_list, my_metrics, user_email)
    assert 'weight' in progress
    assert "Exceeded by 5.0" in progress['weight']
    
    summary = m.metrics_summary(my_metrics, user_email, 'weight', ('2023-01-01', '2023-01-07'))
    assert summary['average'] == 65.0
    print("  Metrics Tests Passed")
    return my_metrics

def test_storage(users, workouts, meals, metrics):
    print("Testing Storage...")
    
    s.save_state(TEST_DIR, users, workouts, meals, metrics)
    assert os.path.exists(os.path.join(TEST_DIR, 'data', 'users.json'))
    
    l_users, l_workouts, l_meals, l_metrics = s.load_state(TEST_DIR)
    assert len(l_users) == len(users)
    assert l_users[0]['email'] == users[0]['email']
    
    backups = s.backup_state(TEST_DIR, BACKUP_DIR)
    assert len(backups) > 0
    assert os.path.exists(os.path.join(BACKUP_DIR, 'users.json'))
    
    valid_entry = {'user_id': 'u1', 'date': '2023-01-01', 'type': 'run', 'duration': 10}
    assert s.validate_workout_entry(valid_entry) is True
    
    invalid_entry = {'user_id': 'u1'}
    assert s.validate_workout_entry(invalid_entry) is False
    # Test 5: Restore
    # Modify data, then restore
    # Original users[0] is Alice
    users[0]['name'] = 'Hacked'
    s.restore_state(TEST_DIR, BACKUP_DIR)
    
    # Reload and check
    l_users_2, _, _, _ = s.load_state(TEST_DIR)
    assert l_users_2[0]['name'] == 'Alice'
    print("  Storage Tests Passed")

def main():
    print("=== Starting Project Tests ===")
    setup_test_env()
    
    try:
        users = test_profiles()
        workouts_list = test_workouts(users)
        meals_list = test_nutrition(users)
        metrics_list = test_metrics(users)
        test_storage(users, workouts_list, meals_list, metrics_list)
        
        print("\n=== All Tests Passed Successfully! ===")
        
    except AssertionError as e:
        print(f"\n!!! Test Failed: {e} !!!")
    except Exception as e:
        print(f"\n!!! An Error Occurred: {e} !!!")
    finally:
        cleanup_test_env()

if __name__ == "__main__":
    main()
