import json

def load_users(path: str) -> list:
    try:
        with open(path, 'r') as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_users(path: str, users: list) -> None:
    with open(path, 'w') as file:
        json.dump(users, file, indent=4)

def register_user(users: list, profile: dict) -> dict:
    for user in users:
        if user['email'] == profile['email']:
            return {}
    
    if 'goals' not in profile:
        profile['goals'] = {}
        
    users.append(profile)
    return profile

def authenticate_user(users: list, email: str, pin: str) -> dict:
    for user in users:
        if user['email'] == email and user['pin'] == pin:
            return user
    return None

def update_goal(users: list, user_id: str, goal_data: dict) -> dict:
    for user in users:
        if user['email'] == user_id:
            if 'goals' not in user:
                user['goals'] = {}
            user['goals'].update(goal_data)
            return user
    return {}