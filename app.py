import json
from pathlib import Path
from datetime import date, datetime, timedelta
import streamlit as st

DATA_FILE = Path("course_tracker_data.json")

st.set_page_config(
    page_title="Online Course Progress Tracker",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- Data --------------------
def load_data():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {
        "courses": [
            {
                "id": 1, "name": "Python for Everybody", "platform": "Coursera",
                "total_lessons": 40, "completed_lessons": 18, "total_hours": 24,
                "start_date": str(date.today() - timedelta(days=28)),
                "last_activity": str(date.today() - timedelta(days=1)),
                "history": [
                    {"date": str(date.today() - timedelta(days=6)), "lessons": 2},
                    {"date": str(date.today() - timedelta(days=5)), "lessons": 1},
                    {"date": str(date.today() - timedelta(days=3)), "lessons": 2},
                    {"date": str(date.today() - timedelta(days=1)), "lessons": 1},
                ],
            },
            {
                "id": 2, "name": "Data Analysis with Python", "platform": "Udemy",
                "total_lessons": 32, "completed_lessons": 9, "total_hours": 18,
                "start_date": str(date.today() - timedelta(days=24)),
                "last_activity": str(date.today() - timedelta(days=10)),
                "history": [
                    {"date": str(date.today() - timedelta(days=18)), "lessons": 2},
                    {"date": str(date.today() - timedelta(days=15)), "lessons": 2},
                    {"date": str(date.today() - timedelta(days=10)), "lessons": 1},
                ],
            },
            {
                "id": 3, "name": "Web Development Bootcamp", "platform": "Udemy",
                "total_lessons": 60, "completed_lessons": 36, "total_hours": 42,
                "start_date": str(date.today() - timedelta(days=35)),
                "last_activity": str(date.today() - timedelta(days=2)),
                "history": [
                    {"date": str(date.today() - timedelta(days=6)), "lessons": 2},
                    {"date": str(date.today() - timedelta(days=4)), "lessons": 1},
                    {"date": str(date.today() - timedelta(days=2)), "lessons": 2},
                ],
            },
        ],
        "weekly_goal": 5,
        "activity_dates": [str(date.today() - timedelta(days=i)) for i in [1, 2, 4, 6]],
        "next_id": 4,
    }


if "data" not in st.session_state:
    st.session_state.data = load_data()


def save_data():
    DATA_FILE.write_text(json.dumps(st.session_state.data, indent=2), encoding="utf-8")


def course_progress(course):
    total = max(int(course["total_lessons"]), 1)
    return min(100, round(int(course["completed_lessons"]) / total * 100))


def weekly_completed(course):
    week_ago = date.today() - timedelta(days=6)
    return sum(
        int(item["lessons"])
        for item in course.get("history", [])
        if date.fromisoformat(item["date"]) >= week_ago
    )


def expected_finish(course):
    remaining = max(0, int(course["total_lessons"]) - int(course["completed_lessons"]))
    if remaining == 0:
        return "Completed"
    history = course.get("history", [])
    if not history:
        return "Not enough activity"
    first_day = min(date.fromisoformat(item["date"]) for item in history)
    elapsed_days = max(1, (date.today() - first_day).days + 1)
    completed = int(course["completed_lessons"])
    if completed <= 0:
        return "Not enough activity"
    lessons_per_day = completed / elapsed_days
    days_left = max(1, round(remaining / lessons_per_day))
    return str(date.today() + timedelta(days=days_left))


def all_weekly_completed():
    return sum(weekly_completed(course) for course in st.session_state.data["courses"])


def current_streak():
    active = set(st.session_state.data.get("activity_dates", []))
    today = date.today()
    check_day = today if str(today) in active else today - timedelta(days=1)
    streak = 0
    while str(check_day) in active:
        streak += 1
        check_day -= timedelta(days=1)
    return streak


def log_lessons(course_id, count):
    course = next(c for c in st.session_state.data["courses"] if c["id"] == course_id)
    remaining = int(course["total_lessons"]) - int(course["completed_lessons"])
    actual = min(int(count), remaining)
    if actual <= 0:
        return
    course["completed_lessons"] += actual
    course["last_activity"] = str(date.today())
    course.setdefault("history", []).append({"date": str(date.today()), "lessons": actual})
    dates = set(st.session_state.data.get("activity_dates", []))
    dates.add(str(date.today()))
    st.session_state.data["activity_dates"] = sorted(dates)
    save_data()


# -------------------- Styling with native Streamlit theme only --------------------
st.title("🎓 Online Course Progress Tracker")
st.caption("PYTHON HACKATHON · A.Y. 2026–27")
st.write("Track your learning, stay consistent, and finish what you start.")

courses = st.session_state.data["courses"]
total_courses = len(courses)
total_lessons = sum(int(c["total_lessons"]) for c in courses)
completed_lessons = sum(int(c["completed_lessons"]) for c in courses)
overall_progress = round(completed_lessons / total_lessons * 100) if total_lessons else 0
total_hours = sum(float(c["total_hours"]) for c in courses)
completed_hours = sum(
    float(c["total_hours"]) * int(c["completed_lessons"]) / max(int(c["total_lessons"]), 1)
    for c in courses
)
stalled = [
    c for c in courses
    if int(c["completed_lessons"]) < int(c["total_lessons"])
    and (date.today() - date.fromisoformat(c["last_activity"])).days >= 7
]

# -------------------- Sidebar --------------------
with st.sidebar:
    st.header("📚 My Learning")
    page = st.radio(
        "Navigate",
        ["Dashboard", "My Courses", "Add a Course", "Goals & Streak"],
        label_visibility="collapsed",
    )
    st.divider()
    st.metric("Weekly lesson goal", f'{st.session_state.data["weekly_goal"]} lessons')
    st.caption("Your data is saved locally in course_tracker_data.json.")

# -------------------- Dashboard --------------------
if page == "Dashboard":
    st.subheader("Overview")
    st.write("A quick look at your learning progress.")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Active courses", total_courses)
    m2.metric("Lessons completed", f"{completed_lessons}/{total_lessons}")
    m3.metric("Overall progress", f"{overall_progress}%")
    m4.metric("Learning hours", f"{completed_hours:.1f}/{total_hours:.0f}")

    st.divider()
    left, right = st.columns([1.5, 1])

    with left:
        st.subheader("Overall progress")
        st.progress(overall_progress / 100)
        st.caption(f"You have completed {completed_lessons} of {total_lessons} lessons.")

        st.subheader("Course progress")
        if courses:
            for course in courses:
                st.write(f"**{course['name']}** — {course_progress(course)}%")
                st.progress(course_progress(course) / 100)
        else:
            st.info("Add your first course to see your progress chart.")

    with right:
        st.subheader("Weekly goal")
        done = all_weekly_completed()
        goal = int(st.session_state.data["weekly_goal"])
        st.metric("Lessons completed this week", f"{done}/{goal}", delta=f"{max(0, done-goal)} above goal" if done >= goal else None)
        st.progress(min(done / max(goal, 1), 1.0))
        st.subheader("Learning streak")
        st.metric("Current streak", f"{current_streak()} days", help="Consecutive days with at least one logged lesson.")
        st.subheader("Stalled courses")
        if stalled:
            for course in stalled:
                days = (date.today() - date.fromisoformat(course["last_activity"])).days
                st.warning(f'**{course["name"]}** — no activity for {days} days')
        else:
            st.success("No stalled courses. Keep it up!")

    st.divider()
    st.subheader("Continue learning")
    if not courses:
        st.info("No courses yet. Add a course to get started.")
    for course in courses:
        pct = course_progress(course)
        with st.container(border=True):
            c1, c2, c3 = st.columns([3, 1, 1])
            with c1:
                st.markdown(f"**{course['name']}**")
                st.caption(f"{course['platform']} · {course['completed_lessons']}/{course['total_lessons']} lessons")
                st.progress(pct / 100)
                st.caption(f"Estimated finish: {expected_finish(course)}")
            with c2:
                st.metric("Progress", f"{pct}%")
            with c3:
                if pct < 100:
                    amount = st.number_input(
                        "Lessons to log", min_value=1, max_value=max(1, int(course["total_lessons"]) - int(course["completed_lessons"])),
                        value=1, step=1, key=f"dash_count_{course['id']}"
                    )
                    if st.button("Log lessons", key=f"dash_log_{course['id']}", use_container_width=True):
                        log_lessons(course["id"], amount)
                        st.success("Progress updated.")
                        st.rerun()
                else:
                    st.success("Completed")

# -------------------- My Courses --------------------
elif page == "My Courses":
    st.subheader("My Courses")
    st.write("Manage your courses and record completed lessons.")
    if not courses:
        st.info("You haven't added any courses yet.")
    for course in courses:
        pct = course_progress(course)
        remaining = max(0, int(course["total_lessons"]) - int(course["completed_lessons"]))
        days_since = (date.today() - date.fromisoformat(course["last_activity"])).days
        with st.container(border=True):
            title_col, percent_col = st.columns([4, 1])
            with title_col:
                st.markdown(f"### {course['name']}")
                st.caption(f"{course['platform']} · {course['total_hours']} total hours")
            with percent_col:
                st.metric("Complete", f"{pct}%")
            st.progress(pct / 100)
            a, b, c, d = st.columns(4)
            a.metric("Lessons", f"{course['completed_lessons']}/{course['total_lessons']}")
            b.metric("Remaining", remaining)
            c.metric("Last activity", f"{days_since} day(s) ago")
            b_hours = float(course["total_hours"]) * int(course["completed_lessons"]) / max(int(course["total_lessons"]), 1)
            d.metric("Hours done", f"{b_hours:.1f}")
            st.caption(f"Estimated finish date at current pace: **{expected_finish(course)}**")
            if remaining:
                with st.form(f"log_form_{course['id']}"):
                    count = st.number_input("Lessons completed now", min_value=1, max_value=remaining, value=1, step=1)
                    submitted = st.form_submit_button("Update progress", type="primary")
                    if submitted:
                        log_lessons(course["id"], count)
                        st.success("Course progress saved.")
                        st.rerun()
            else:
                st.success("🎉 Course completed!")
            if remaining and weekly_completed(course) > 0:
                st.caption(f"{weekly_completed(course)} lesson(s) logged in the last 7 days.")

            with st.expander("Course actions"):
                if st.button("Delete course", key=f"delete_{course['id']}", type="secondary"):
                    st.session_state.data["courses"] = [c for c in courses if c["id"] != course["id"]]
                    save_data()
                    st.rerun()

# -------------------- Add a Course --------------------
elif page == "Add a Course":
    st.subheader("Add a new course")
    st.write("Enter the course details to start tracking your progress.")
    with st.form("add_course_form", clear_on_submit=True):
        name = st.text_input("Course name", placeholder="e.g. Complete Python Bootcamp")
        platform = st.selectbox("Learning platform", ["Udemy", "Coursera", "edX", "YouTube", "Skillshare", "Other"])
        custom_platform = ""
        if platform == "Other":
            custom_platform = st.text_input("Platform name")
        col1, col2 = st.columns(2)
        with col1:
            lessons = st.number_input("Total lessons", min_value=1, max_value=10000, value=20, step=1)
            hours = st.number_input("Total course hours", min_value=1.0, max_value=10000.0, value=10.0, step=1.0)
        with col2:
            completed = st.number_input("Lessons already completed", min_value=0, max_value=10000, value=0, step=1)
            started = st.date_input("Start date", value=date.today())
        submit = st.form_submit_button("Add course", type="primary", use_container_width=True)
        if submit:
            if not name.strip():
                st.error("Please enter a course name.")
            elif completed > lessons:
                st.error("Completed lessons cannot exceed total lessons.")
            else:
                new_id = st.session_state.data["next_id"]
                st.session_state.data["next_id"] += 1
                st.session_state.data["courses"].append({
                    "id": new_id,
                    "name": name.strip(),
                    "platform": custom_platform.strip() if platform == "Other" and custom_platform.strip() else platform,
                    "total_lessons": int(lessons),
                    "completed_lessons": int(completed),
                    "total_hours": float(hours),
                    "start_date": str(started),
                    "last_activity": str(date.today()) if completed > 0 else str(started),
                    "history": ([{"date": str(date.today()), "lessons": int(completed)}] if completed > 0 else []),
                })
                if completed > 0:
                    dates = set(st.session_state.data.get("activity_dates", []))
                    dates.add(str(date.today()))
                    st.session_state.data["activity_dates"] = sorted(dates)
                save_data()
                st.success("Course added successfully!")
                st.rerun()

# -------------------- Goals & Streak --------------------
elif page == "Goals & Streak":
    st.subheader("Goals & Streak")
    st.write("Set a weekly target and build a consistent learning habit.")
    with st.form("goal_form"):
        new_goal = st.number_input(
            "Weekly lesson goal",
            min_value=1, max_value=200,
            value=int(st.session_state.data["weekly_goal"]),
            step=1,
        )
        if st.form_submit_button("Save weekly goal", type="primary"):
            st.session_state.data["weekly_goal"] = int(new_goal)
            save_data()
            st.success("Weekly goal updated.")
            st.rerun()

    done = all_weekly_completed()
    goal = int(st.session_state.data["weekly_goal"])
    st.metric("This week's progress", f"{done} / {goal} lessons")
    st.progress(min(done / max(goal, 1), 1.0))
    if done >= goal:
        st.success("Weekly goal achieved. Excellent work!")
    else:
        st.info(f"{goal - done} more lesson(s) to reach your weekly goal.")

    st.metric("Current learning streak", f"{current_streak()} day(s)")
    st.caption("A day counts when you log at least one completed lesson.")
    st.subheader("Recent activity")
    activity = sorted(st.session_state.data.get("activity_dates", []), reverse=True)[:14]
    if activity:
        for day in activity:
            st.write(f"📅 **{day}** — Lesson(s) logged")
    else:
        st.info("Your activity history will appear here after you log lessons.")

st.divider()
st.caption("Online Course Progress Tracker · PYTHON HACKATHON · A.Y. 2026–27")
