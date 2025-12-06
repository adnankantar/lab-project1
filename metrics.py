def log_metric(metrics, metric_data):
    metrics.append(metric_data)

def generate_ascii_chart(values):
    if not values:
        print("No data to chart.")
        return

    min_val = min(values)
    max_val = max(values)
    range_val = max_val - min_val
    if range_val == 0:
        range_val = 1

    print("\n--- Trend Chart ---")
    for val in values:
        normalized = (val - min_val) / range_val
        bar_length = int(normalized * 20)
        print(f"{val:6.1f} | {'*' * bar_length}")
    print("-------------------")

def goal_progress(users, metrics, user_id):
    progress_report = {}
    user_goals = {}
    
    for user in users:
        if user['email'] == user_id:
            user_goals = user.get('goals', {})
            break
            
    if not user_goals:
        return {"Error": "No goals set for this user."}

    latest_metrics = {}
    for metric in metrics:
        if metric.get('user_id') == user_id:
            m_type = metric.get('type')
            latest_metrics[m_type] = float(metric.get('value', 0))

    for goal_type, goal_value in user_goals.items():
        current_value = latest_metrics.get(goal_type)
        if current_value is not None:
            diff = float(goal_value) - current_value
            if diff > 0:
                progress_report[goal_type] = f"Current: {current_value}, Goal: {goal_value}. {diff:.1f} to go!"
            elif diff < 0:
                progress_report[goal_type] = f"Current: {current_value}, Goal: {goal_value}. Exceeded by {abs(diff):.1f}!"
            else:
                progress_report[goal_type] = f"Goal reached! ({current_value})"
        else:
            progress_report[goal_type] = "No data recorded yet."
            
    return progress_report