def register_user(users, profile):
    for user in users:
        if user['email'] == profile['email']:
            return False
    if 'goals' not in profile:
        profile['goals'] = {}
    users.append(profile)
    return True

def authenticate_user(users, email, pin):
    for user in users:
        if user['email'] == email and user['pin'] == pin:
            return user
    return None

def update_goal(users, user_id, goal_data):
    for user in users:
        if user['email'] == user_id:
            if 'goals' not in user:
                user['goals'] = {}
            user['goals'].update(goal_data)
            return True
    return False