from drafter import *
from dataclasses import dataclass
from bakery import assert_equal


@dataclass
class Habit:
    """
    Represents a single daily habit tracked by the user.

    Attributes:
        name (str): The name or description of the habit.
        category (str): The category (Academic, Health, Personal, Other).
        priority (str): The priority level (High, Medium, Low).
        completed (bool): Whether the habit is completed today.
        streak (int): Number of consecutive days completed.
    """
    name: str
    category: str
    priority: str
    completed: bool
    streak: int


@dataclass
class State:
    """
    Stores the overall state of the habit tracker web application.

    Attributes:
        habits (list[Habit]): List of all Habit objects.
        total_habits (int): Total number of habits in the list.
        completed_count (int): Number of habits marked as completed.
        progress_percentage (float): Percentage of habits completed today.
    """
    habits: list[Habit]
    total_habits: int
    completed_count: int
    progress_percentage: float


def update_stats(state: State) -> None:
    """
    Recalculates total habits, completed count, and progress percentage.

    Args:
        state (State): The current application state to update.
    """
    state.total_habits = len(state.habits)
    completed = 0

    for habit in state.habits:
        if habit.completed:
            completed = completed + 1

    state.completed_count = completed

    if state.total_habits > 0:
        raw_percent = (state.completed_count / state.total_habits) * 100
        state.progress_percentage = round(raw_percent, 1)
    else:
        state.progress_percentage = 0.0


def build_navbar() -> list:
    """
    Creates a simple navigation bar with buttons to switch between pages.

    Returns:
        list: A list of Drafter Button components for page navigation.
    """
    return [
        Row(
            Button("Dashboard", "change_habbit_status"),
            Button("Add Habit", "add_habit_page"),
            Button("All Habits", "view_all_habits"),
            Button("Completed", "view_completed_habits"),
            Button("Unfinished", "view_unfinished_habits")
        ),
        HorizontalRule()
    ]


@route
def change_habbit_status(state: State) -> Page:
    """
    Displays the main dashboard with progress metrics and quick navigation.

    Args:
        state (State): The current application state.

    Returns:
        Page: The rendered home dashboard page.
    """
    update_stats(state)

    content = [
        Header("Daily Habit Tracker Dashboard"),
        "Stay organized and build consistent daily routines."
    ]
    content.extend(build_navbar())

    high_priority_left = 0
    for habit in state.habits:
        if habit.priority == "High" and not habit.completed:
            high_priority_left = high_priority_left + 1

    if high_priority_left > 0:
        banner_text = "⚡ Reminder: " + str(high_priority_left) + " high-priority habit(s) left today!"
    else:
        banner_text = "🌟 Great job! All high-priority habits are complete."

    content.extend([
        Header("Today's Progress", 2),
        "Completed: " + str(state.completed_count) + " / " + str(state.total_habits) + " habits",
        "Completion Rate: " + str(state.progress_percentage) + "%",
        Link(ProgressBar(int(state.progress_percentage), 100), "view_all_habits"),
        LineBreak(),
        Div(banner_text),
        LineBreak(),
        Button("View & Check Off Habits", "view_all_habits")
    ])

    return Page(state, content)


@route
def index(state: State) -> Page:
    """
    Default entry route for Drafter that forwards to change_habbit_status.
    """
    return change_habbit_status(state)


@route
def add_habit_page(state: State) -> Page:
    """
    Displays the form page where users can enter details for a new habit.

    Args:
        state (State): The current application state.

    Returns:
        Page: The rendered add habit form page.
    """
    content = [Header("Add a New Habit")]
    content.extend(build_navbar())

    content.extend([
        "Habit Name:",
        TextBox("name", ""),
        LineBreak(),
        "Category:",
        SelectBox("category", ["Academic", "Health", "Personal", "Other"], "Academic"),
        LineBreak(),
        "Priority Level:",
        SelectBox("priority", ["High", "Medium", "Low"], "Medium"),
        LineBreak(),
        Button("Save Habit", "submit_new_habit")
    ])

    return Page(state, content)


@route
def submit_new_habit(state: State, name: str, category: str, priority: str) -> Page:
    """
    Creates a new Habit from form inputs, adds it to State, and redirects to All Habits.

    Args:
        state (State): The current application state.
        name (str): Name of the new habit entered by the user.
        category (str): Selected category for the habit.
        priority (str): Selected priority level for the habit.

    Returns:
        Page: The updated All Habits page (or Add Habit page if name is blank).
    """
    clean_name = name.strip()
    if clean_name == "":
        return add_habit_page(state)

    new_habit = Habit(
        name=clean_name,
        category=category,
        priority=priority,
        completed=False,
        streak=0
    )
    state.habits.append(new_habit)
    update_stats(state)
    return view_all_habits(state)


@route
def view_all_habits(state: State) -> Page:
    """
    Displays all habits with buttons to toggle completion or delete a habit.

    Args:
        state (State): The current application state.

    Returns:
        Page: The rendered All Habits list page.
    """
    update_stats(state)
    content = [Header("All Daily Habits")]
    content.extend(build_navbar())

    if len(state.habits) == 0:
        content.append("No habits added yet. Click 'Add Habit' to get started!")
        return Page(state, content)

    index_num = 0
    for habit in state.habits:
        if habit.completed:
            status_text = "[DONE]"
            button_label = "Undo"
        else:
            status_text = "[TODO]"
            button_label = "Check Off"

        habit_line = status_text + " " + habit.name + " (" + habit.category + ")"

        content.append(
            Div(
                Row(
                    habit_line,
                    Button(button_label, "toggle_habit_status", [Argument("habit_index", index_num)]),
                    Button("Delete", "delete_habit", [Argument("habit_index", index_num)])
                )
            )
        )
        index_num = index_num + 1

    return Page(state, content)


@route
def toggle_habit_status(state: State, habit_index: int) -> Page:
    """
    Toggles a habit between completed and incomplete and updates its streak.

    Args:
        state (State): The current application state.
        habit_index (int): The list index of the habit to toggle.

    Returns:
        Page: The refreshed All Habits page.
    """
    if 0 <= habit_index < len(state.habits):
        habit = state.habits[habit_index]
        if habit.completed:
            habit.completed = False
            if habit.streak > 0:
                habit.streak = habit.streak - 1
        else:
            habit.completed = True
            habit.streak = habit.streak + 1

    update_stats(state)
    return view_all_habits(state)


@route
def delete_habit(state: State, habit_index: int) -> Page:
    """
    Deletes a habit from the list by its index.

    Args:
        state (State): The current application state.
        habit_index (int): The list index of the habit to remove.

    Returns:
        Page: The refreshed All Habits page.
    """
    if 0 <= habit_index < len(state.habits):
        state.habits.pop(habit_index)

    update_stats(state)
    return view_all_habits(state)


@route
def view_completed_habits(state: State) -> Page:
    """
    Displays only the habits that have been marked as completed today.

    Args:
        state (State): The current application state.

    Returns:
        Page: The rendered Completed Habits page.
    """
    content = [Header("Completed Habits Today")]
    content.extend(build_navbar())

    found_any = False
    for habit in state.habits:
        if habit.completed:
            found_any = True
            content.append(Div("- " + habit.name + " (" + habit.category + ")"))

    if not found_any:
        content.append("You haven't completed any habits yet today.")

    return Page(state, content)


@route
def view_unfinished_habits(state: State) -> Page:
    """
    Displays only the remaining habits that are not yet completed today.

    Args:
        state (State): The current application state.

    Returns:
        Page: The rendered Unfinished Habits page.
    """
    content = [Header("Unfinished Habits Remaining")]
    content.extend(build_navbar())

    found_any = False
    for habit in state.habits:
        if not habit.completed:
            found_any = True
            content.append(Div("- " + habit.name + " (" + habit.category + ")"))

    if not found_any:
        content.append("All habits for today are finished!")

    return Page(state, content)


def test_update_stats():
    """
    Tests that update_stats correctly calculates totals and percentages.
    """
    test_habits = [
        Habit("Read", "Academic", "High", True, 1),
        Habit("Water", "Health", "Medium", True, 3),
        Habit("Walk", "Personal", "Low", False, 0)
    ]
    test_state = State(habits=test_habits, total_habits=0, completed_count=0, progress_percentage=0.0)
    
    update_stats(test_state)
    
    assert_equal(test_state.total_habits, 3)
    assert_equal(test_state.completed_count, 2)
    assert_equal(test_state.progress_percentage, 66.7)

test_update_stats()


initial_habits = [
    Habit("Read", "Academic", "High", False, 1),
    Habit("Water", "Health", "Medium", True, 3),
    Habit("Walk", "Personal", "Low", False, 0)
]

initial_state = State(
    habits=initial_habits,
    total_habits=3,
    completed_count=1,
    progress_percentage=33.3
)

start_server(initial_state)
