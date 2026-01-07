import json
import os
import shutil
from datetime import datetime

def load_state(base_dir: str) -> tuple[list, list, list, list]:
    data_dir = os.path.join(base_dir, 'data')
    data = {}
    filenames = ['users.json', 'workouts.json', 'meals.json', 'metrics.json']
    
    if not os.path.exists(data_dir):
        return [], [], [], []

    for filename in filenames:
        filepath = os.path.join(data_dir, filename)
        key = filename.replace('.json', '')
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r') as f:
                    data[key] = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading {filename}: {e}")
                data[key] = []
        else:
            data[key] = []
            
    return data.get('users', []), data.get('workouts', []), data.get('meals', []), data.get('metrics', [])

def save_state(base_dir: str, users: list, workouts: list, meals: list, metrics: list) -> None:
    data_dir = os.path.join(base_dir, 'data')
    if not os.path.exists(data_dir):
        try:
            os.makedirs(data_dir)
        except OSError as e:
            print(f"Error creating directory {data_dir}: {e}")
            return

    data_map = {
        'users.json': users,
        'workouts.json': workouts,
        'meals.json': meals,
        'metrics.json': metrics
    }

    for filename, data_list in data_map.items():
        filepath = os.path.join(data_dir, filename)
        try:
            with open(filepath, 'w') as f:
                json.dump(data_list, f, indent=4)
        except IOError as e:
            print(f"Error saving {filename}: {e}")

def backup_state(base_dir: str, backup_dir: str) -> list:
    data_dir = os.path.join(base_dir, 'data')
    if not os.path.exists(data_dir):
        print(f"Source directory {data_dir} does not exist.")
        return []

    if not os.path.exists(backup_dir):
        try:
            os.makedirs(backup_dir)
        except OSError as e:
            print(f"Error creating backup directory {backup_dir}: {e}")
            return []

    filenames = ['users.json', 'workouts.json', 'meals.json', 'metrics.json']
    backed_up_files = []
    
    for filename in filenames:
        src_path = os.path.join(data_dir, filename)
        dst_path = os.path.join(backup_dir, filename)
        
        if os.path.exists(src_path):
            try:
                shutil.copy2(src_path, dst_path)
                backed_up_files.append(filename)
                print(f"Backed up {filename}")
            except IOError as e:
                print(f"Error backing up {filename}: {e}")
                
    return backed_up_files

def restore_state(base_dir: str, backup_dir: str) -> bool:
    data_dir = os.path.join(base_dir, 'data')
    if not os.path.exists(backup_dir):
        print("No backup directory found.")
        return False
        
    if not os.path.exists(data_dir):
        try:
            os.makedirs(data_dir)
        except OSError:
            return False

    filenames = ['users.json', 'workouts.json', 'meals.json', 'metrics.json']
    success = False
    
    for filename in filenames:
        src_path = os.path.join(backup_dir, filename)
        dst_path = os.path.join(data_dir, filename)
        
        if os.path.exists(src_path):
            try:
                shutil.copy2(src_path, dst_path)
                print(f"Restored {filename}")
                success = True
            except IOError as e:
                print(f"Error restoring {filename}: {e}")
    
    return success

def validate_workout_entry(entry: dict) -> bool:
    required_fields = ['user_id', 'date', 'type', 'duration']
    
    for field in required_fields:
        if field not in entry:
            return False
            
    try:
        duration = float(entry['duration'])
        if duration <= 0:
            return False
    except (ValueError, TypeError):
        return False
        
    try:
        datetime.strptime(entry['date'], '%Y-%m-%d')
    except ValueError:
        return False
        
    return True