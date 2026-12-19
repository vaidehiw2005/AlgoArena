from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app import models  # noqa: F401
from app.database import Base, SessionLocal, engine
from app.models import DifficultyLevel, Problem, Submission, Topic, User
from app.security import hash_password

TOPICS_DATA = [
    {
        "name": "Arrays & Hashing",
        "slug": "arrays",
        "description": "Array scans, prefix sums, sorting intervals, and hash maps.",
    },
    {
        "name": "Binary Search",
        "slug": "binary-search",
        "description": "Monotonic search spaces and logarithmic boundary narrowing.",
    },
    {
        "name": "Trees",
        "slug": "trees",
        "description": "Binary tree traversals, recursion depth, and structural invariants.",
    },
    {
        "name": "Graphs",
        "slug": "graphs",
        "description": "Adjacency lists, BFS shortest paths, and DFS traversal.",
    },
    {
        "name": "Dynamic Programming",
        "slug": "dynamic-programming",
        "description": "Overlapping subproblems, state transitions, and space optimization.",
    },
]

PROBLEMS_DATA = [
    {
        "title": "Two Sum",
        "slug": "two-sum",
        "difficulty": DifficultyLevel.EASY,
        "platform_url": "https://leetcode.com/problems/two-sum/",
        "solution_path": "dsa-solutions/arrays/two_sum.cpp",
        "needs_revision": False,
        "topic_slug": "arrays",
        "submission": {
            "language": "C++",
            "time_complexity": "O(n)",
            "space_complexity": "O(n)",
            "notes": "Single-pass unordered_map storing target - nums[i] lookups.",
        },
    },
    {
        "title": "Merge Intervals",
        "slug": "merge-intervals",
        "difficulty": DifficultyLevel.MEDIUM,
        "platform_url": "https://leetcode.com/problems/merge-intervals/",
        "solution_path": "dsa-solutions/arrays/merge_intervals.cpp",
        "needs_revision": True,
        "topic_slug": "arrays",
        "submission": {
            "language": "C++",
            "time_complexity": "O(n log n)",
            "space_complexity": "O(n)",
            "notes": "Sort by start coordinate; extend merged.back()[1] when intervals overlap.",
        },
    },
    {
        "title": "Binary Search",
        "slug": "binary-search",
        "difficulty": DifficultyLevel.EASY,
        "platform_url": "https://leetcode.com/problems/binary-search/",
        "solution_path": "dsa-solutions/binary_search/binary_search.cpp",
        "needs_revision": False,
        "topic_slug": "binary-search",
        "submission": {
            "language": "C++",
            "time_complexity": "O(log n)",
            "space_complexity": "O(1)",
            "notes": "Used left + (right - left) / 2 to avoid integer overflow.",
        },
    },
    {
        "title": "Maximum Depth of Binary Tree",
        "slug": "maximum-depth-of-binary-tree",
        "difficulty": DifficultyLevel.EASY,
        "platform_url": "https://leetcode.com/problems/maximum-depth-of-binary-tree/",
        "solution_path": "dsa-solutions/trees/max_depth_binary_tree.cpp",
        "needs_revision": False,
        "topic_slug": "trees",
        "submission": {
            "language": "C++",
            "time_complexity": "O(n)",
            "space_complexity": "O(h)",
            "notes": "Recursive post-order traversal returning 1 + max(left, right).",
        },
    },
    {
        "title": "Shortest Path in Unweighted Graph (BFS)",
        "slug": "shortest-path-unweighted-graph-bfs",
        "difficulty": DifficultyLevel.MEDIUM,
        "platform_url": "https://www.geeksforgeeks.org/shortest-path-unweighted-graph/",
        "solution_path": "dsa-solutions/graphs/bfs_shortest_path.cpp",
        "needs_revision": True,
        "topic_slug": "graphs",
        "submission": {
            "language": "C++",
            "time_complexity": "O(V + E)",
            "space_complexity": "O(V)",
            "notes": "Level-order BFS guarantees minimum edge distance from source.",
        },
    },
    {
        "title": "Coin Change",
        "slug": "coin-change",
        "difficulty": DifficultyLevel.MEDIUM,
        "platform_url": "https://leetcode.com/problems/coin-change/",
        "solution_path": "dsa-solutions/dynamic_programming/coin_change.cpp",
        "needs_revision": True,
        "topic_slug": "dynamic-programming",
        "submission": {
            "language": "C++",
            "time_complexity": "O(amount * coins.size())",
            "space_complexity": "O(amount)",
            "notes": "1D DP table initialized to amount + 1; watch out for unreachable states.",
        },
    },
    {
        "title": "Climbing Stairs",
        "slug": "climbing-stairs",
        "difficulty": DifficultyLevel.EASY,
        "platform_url": "https://leetcode.com/problems/climbing-stairs/",
        "solution_path": "dsa-solutions/dynamic_programming/climbing_stairs.cpp",
        "needs_revision": False,
        "topic_slug": "dynamic-programming",
        "submission": {
            "language": "C++",
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "notes": "Reduced 1D DP array to two rolling variables (prev1, prev2).",
        },
    },
]


def seed_database(db: Session) -> None:
    # 1. Seed default demo user (checks both username and email for idempotency)
    demo_user = db.scalar(
        select(User).where(
            or_(User.username == "demo_user", User.email == "demo@algoarena.dev")
        )
    )
    if not demo_user:
        demo_user = User(
            username="demo_user",
            email="demo@algoarena.dev",
            hashed_password=hash_password("AlgoArenaDemo123!"),
        )
        db.add(demo_user)
        db.flush()

    # 2. Seed topics
    topic_by_slug: dict[str, Topic] = {}
    for item in TOPICS_DATA:
        topic = db.scalar(select(Topic).where(Topic.slug == item["slug"]))
        if not topic:
            topic = Topic(
                name=item["name"],
                slug=item["slug"],
                description=item["description"],
            )
            db.add(topic)
            db.flush()
        topic_by_slug[item["slug"]] = topic

    # 3. Seed problems & initial submission per problem
    for item in PROBLEMS_DATA:
        topic = topic_by_slug[item["topic_slug"]]
        problem = db.scalar(select(Problem).where(Problem.slug == item["slug"]))
        if not problem:
            problem = Problem(
                title=item["title"],
                slug=item["slug"],
                difficulty=item["difficulty"],
                platform_url=item["platform_url"],
                solution_path=item["solution_path"],
                needs_revision=item["needs_revision"],
                topic_id=topic.id,
            )
            db.add(problem)
            db.flush()

        existing_sub = db.scalar(
            select(Submission).where(
                Submission.user_id == demo_user.id,
                Submission.problem_id == problem.id,
            )
        )
        if not existing_sub and "submission" in item:
            sub_data = item["submission"]
            submission = Submission(
                user_id=demo_user.id,
                problem_id=problem.id,
                language=sub_data["language"],
                time_complexity=sub_data["time_complexity"],
                space_complexity=sub_data["space_complexity"],
                notes=sub_data["notes"],
            )
            db.add(submission)

    db.commit()


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
        print("AlgoArena database seeded successfully (idempotent).")
    finally:
        db.close()   


if __name__ == "__main__":
    main()
