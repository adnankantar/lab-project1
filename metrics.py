from datetime import datetime

def log_metric(metrics: list, metric_data: dict) -> dict:
    if 'user_id' not in metric_data or 'date' not in metric_data or 'value' not in metric_data:
        return {}
        
    for m in metrics:
        if (m['user_id'] == metric_data['user_id'] and 
            m['date'] == metric_data['date'] and 
            m.get('type') == metric_data.get('type')):
            return {}

    metric_id = datetime.now().strftime('%Y%m%d%H%M%S')
    count = 1
    original_id = metric_id
    while any(m['id'] == metric_id for m in metrics):
        metric_id = f"{original_id}_{count}"
        count += 1
    
    metric_data['id'] = metric_id
    metrics.append(metric_data)
    return metric_data

def metrics_summary(metrics: list, user_id: str, metric_type: str, period: tuple[str, str]) -> dict:
    summary = {
        'min': 0.0,
        'max': 0.0,
        'average': 0.0
    }
    
    values = []
    
    try:
        start_date = datetime.strptime(period[0], '%Y-%m-%d').date()
        end_date = datetime.strptime(period[1], '%Y-%m-%d').date()
    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD.")
        return summary

    for metric in metrics:
        if metric.get('user_id') == user_id and metric.get('type') == metric_type:
            try:
                metric_date = datetime.strptime(metric['date'], '%Y-%m-%d').date()
                if start_date <= metric_date <= end_date:
                    values.append(float(metric.get('value', 0)))
            except (ValueError, TypeError):
                continue
    
    if values:
        summary['min'] = min(values)
        summary['max'] = max(values)
        summary['average'] = sum(values) / len(values)
        
    return summary

def generate_ascii_chart(values: list[float]) -> str:
    if not values:
        return "No data to chart."

    try:
        min_val = min(values)
        max_val = max(values)
    except TypeError:
        return "Invalid data for chart."

    range_val = max_val - min_val
    if range_val == 0:
        range_val = 1

    chart_lines = ["\n--- Trend Chart ---"]
    for val in values:
        try:
            val_float = float(val)
            normalized = (val_float - min_val) / range_val
            bar_length = int(normalized * 20)
            chart_lines.append(f"{val_float:6.1f} | {'*' * bar_length}")
        except ValueError:
            continue
    chart_lines.append("-------------------")
    
    return "\n".join(chart_lines)

def goal_progress(users: list, metrics: list, user_id: str) -> dict:
    progress_report = {}
    user_goals = {}
    
    for user in users:
        if user['email'] == user_id:
            user_goals = user.get('goals', {})
            break
            
    if not user_goals:
        return {"Error": "No goals set for this user."}

    latest_metrics = {}
    
    metric_dates = {}
    
    for metric in metrics:
        if metric.get('user_id') == user_id:
            m_type = metric.get('type')
            m_date_str = metric.get('date')
            try:
                m_value = float(metric.get('value', 0))
                m_date = datetime.strptime(m_date_str, '%Y-%m-%d')
                
                if m_type not in latest_metrics:
                    latest_metrics[m_type] = m_value
                    metric_dates[m_type] = m_date
                else:
                    if m_date >= metric_dates[m_type]:
                        latest_metrics[m_type] = m_value
                        metric_dates[m_type] = m_date
            except (ValueError, TypeError):
                continue

    for goal_type, goal_value in user_goals.items():
        if goal_type in latest_metrics:
            current_value = latest_metrics[goal_type]
            try:
                goal_num = float(goal_value)
                diff = goal_num - current_value
                
                if diff > 0:
                    progress_report[goal_type] = f"Current: {current_value}, Goal: {goal_num}. {diff:.1f} to go!"
                elif diff < 0:
                    progress_report[goal_type] = f"Current: {current_value}, Goal: {goal_num}. Exceeded by {abs(diff):.1f}!"
                else:
                    progress_report[goal_type] = f"Goal reached! ({current_value})"
            except ValueError:
                 progress_report[goal_type] = f"Invalid goal value for {goal_type}"
        else:
            progress_report[goal_type] = "No data recorded yet."
            
    return progress_report