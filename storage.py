import json
import os
import shutil

def load_state(base_dir):
    data = {}
    filenames = ['users.json', 'workouts.json', 'meals.json', 'metrics.json']
    
    if not os.path.exists(base_dir):
        try:
            os.makedirs(base_dir)
        except OSError as e:
            print(f"Error creating directory {base_dir}: {e}")
            return [], [], [], []

    for filename in filenames:
        filepath = os.path.join(base_dir, filename)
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

def save_state(base_dir, users, workouts, meals, metrics):
    if not os.path.exists(base_dir):
        try:
            os.makedirs(base_dir)
        except OSError as e:
            print(f"Error creating directory {base_dir}: {e}")
            return

    data_map = {
        'users.json': users,
        'workouts.json': workouts,
        'meals.json': meals,
        'metrics.json': metrics
    }

    for filename, data_list in data_map.items():
        filepath = os.path.join(base_dir, filename)
        try:
            with open(filepath, 'w') as f:
                json.dump(data_list, f, indent=4)
        except IOError as e:
            print(f"Error saving {filename}: {e}")

def backup_state(base_dir, backup_dir):
    if not os.path.exists(base_dir):
        print(f"Source directory {base_dir} does not exist.")
        return

    if not os.path.exists(backup_dir):
        try:
            os.makedirs(backup_dir)
        except OSError as e:
            print(f"Error creating backup directory {backup_dir}: {e}")
            return

    filenames = ['users.json', 'workouts.json', 'meals.json', 'metrics.json']
    
    for filename in filenames:
        src_path = os.path.join(base_dir, filename)
        dst_path = os.path.join(backup_dir, filename)
        
        if os.path.exists(src_path):
            try:
                shutil.copy2(src_path, dst_path)
                print(f"Backed up {filename}")
            except IOError as e:
                print(f"Error backing up {filename}: {e}")