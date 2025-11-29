from datetime import date, datetime


def detect_circular_dependencies(tasks_dict):
    """Detect circular dependencies using DFS and mark ALL tasks in cycles."""

    def has_cycle(task_id, visited, rec_stack, path):
        visited.add(task_id)
        rec_stack.add(task_id)
        path.append(task_id)

        task = tasks_dict.get(task_id)
        if task:
            for dep_id in task.get("dependencies", []):
                if dep_id not in visited:
                    cycle_tasks = has_cycle(dep_id, visited, rec_stack, path)
                    if cycle_tasks:
                        return cycle_tasks
                elif dep_id in rec_stack:
                    # Found cycle - extract all tasks in the cycle
                    cycle_start_idx = path.index(dep_id)
                    return set(path[cycle_start_idx:])

        rec_stack.remove(task_id)
        path.pop()
        return None

    all_cycle_tasks = set()
    visited = set()

    for task_id in tasks_dict:
        if task_id not in visited:
            cycle_tasks = has_cycle(task_id, visited, set(), [])
            if cycle_tasks:
                all_cycle_tasks.update(cycle_tasks)

    return all_cycle_tasks


def calculate_urgency_score(due_date):
    """Calculate urgency score based on due date."""
    if not due_date:
        return 0

    today = date.today()
    if isinstance(due_date, str):
        due_date = datetime.strptime(due_date, "%Y-%m-%d").date()

    days_until_due = (due_date - today).days

    if days_until_due < 0:
        # Overdue: scale based on how overdue (max 10)
        return min(10, 10 + abs(days_until_due) * 0.5)
    elif days_until_due == 0:
        return 10  # Due today
    elif days_until_due <= 3:
        return 9
    elif days_until_due <= 7:
        return 7
    elif days_until_due <= 14:
        return 5
    else:
        return max(1, 10 - (days_until_due / 7))


def calculate_effort_score(estimated_hours):
    """Calculate effort score - lower effort = higher score (quick wins)."""
    if estimated_hours <= 0:
        estimated_hours = 1
    # Normalize to 0-10 scale, inverse relationship
    return 10 / (1 + estimated_hours / 2)


def calculate_dependency_score(task_id, tasks_dict):
    """Calculate how many tasks depend on this one."""
    count = 0
    for task in tasks_dict.values():
        if task_id in task.get("dependencies", []):
            count += 1
    return min(10, count * 2)  # Scale up dependency impact


def calculate_task_score(task, tasks_dict, weights=None, has_cycle=False):
    """Calculate priority score for a single task."""
    if weights is None:
        weights = {
            "urgency": 0.4,
            "importance": 0.3,
            "effort": 0.15,
            "dependencies": 0.15,
        }

    task_id = task.get("title")  # Using title as ID for simplicity

    urgency_score = calculate_urgency_score(task.get("due_date"))
    importance_score = task.get("importance", 5)
    effort_score = calculate_effort_score(task.get("estimated_hours", 1))
    dependency_score = calculate_dependency_score(task_id, tasks_dict)

    final_score = (
        urgency_score * weights["urgency"]
        + importance_score * weights["importance"]
        + effort_score * weights["effort"]
        + dependency_score * weights["dependencies"]
    )

    # Apply penalty for circular dependencies
    if has_cycle:
        final_score *= 0.7

    return round(final_score, 2)


def generate_explanation(
    task, urgency_score, importance_score, effort_score, dependency_score, has_cycle
):
    """Generate human-readable explanation for the score."""
    reasons = []

    if urgency_score >= 9:
        reasons.append("urgently due or overdue")
    elif urgency_score >= 7:
        reasons.append("due soon")

    if importance_score >= 8:
        reasons.append("high importance")

    if effort_score >= 7:
        reasons.append("quick win (low effort)")

    if dependency_score >= 4:
        reasons.append("blocks other tasks")

    if has_cycle:
        reasons.append("⚠️ circular dependency detected")

    if not reasons:
        reasons.append("balanced priority")

    return ", ".join(reasons).capitalize()


def calculate_priority(tasks, weights=None):
    """Calculate priority for all tasks and return sorted list."""
    if not tasks:
        return []

    # Create task dictionary for dependency lookups
    tasks_dict = {task.get("title"): task for task in tasks}

    # Detect circular dependencies
    cycles = detect_circular_dependencies(tasks_dict)

    # Calculate scores for all tasks
    prioritized_tasks = []
    for task in tasks:
        task_id = task.get("title")
        has_cycle = task_id in cycles

        urgency_score = calculate_urgency_score(task.get("due_date"))
        importance_score = task.get("importance", 5)
        effort_score = calculate_effort_score(task.get("estimated_hours", 1))
        dependency_score = calculate_dependency_score(task_id, tasks_dict)

        score = calculate_task_score(task, tasks_dict, weights, has_cycle)
        explanation = generate_explanation(
            task,
            urgency_score,
            importance_score,
            effort_score,
            dependency_score,
            has_cycle,
        )

        prioritized_tasks.append(
            {
                "title": task.get("title"),
                "due_date": task.get("due_date"),
                "estimated_hours": task.get("estimated_hours", 1),
                "importance": importance_score,
                "dependencies": task.get("dependencies", []),
                "score": score,
                "explanation": explanation,
                "cycle_penalty": has_cycle,
            }
        )

    # Sort by score (highest first)
    prioritized_tasks.sort(key=lambda x: x["score"], reverse=True)
    return prioritized_tasks
