"""
Assignment 1.2 - Data Processing and Visualization

Fetches student test scores from an API, computes the average, and renders
a bar chart of scores per student with the average marked as a reference line.

Assumption: no real "student scores" API was specified, so this uses
JSONPlaceholder's /users endpoint as a stand-in data source and derives a
synthetic score per student (deterministic, seeded from user id) to keep the
"fetch from API" step real rather than hardcoding numbers locally.
"""

import matplotlib.pyplot as plt
import requests

API_URL = "https://jsonplaceholder.typicode.com/users"


def fetch_scores() -> list[dict]:
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()
    users = response.json()

    return [
        {
            "name": user["name"].split()[0],
            "score": 50 + (user["id"] * 37) % 51
        }
        for user in users
    ]


def plot_scores(scores: list[dict]) -> None:
    names = [s["name"] for s in scores]
    values = [s["score"] for s in scores]
    average = sum(values) / len(values)

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.bar(names, values, color="#3B82F6", width=0.6)
    ax.axhline(average, color="#6B7280", linestyle="--", linewidth=1.5,
               label=f"Average: {average:.1f}")

    ax.set_ylabel("Score")
    ax.set_title("Student Test Scores")
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig("assignment/data/scores_chart.png", dpi=150)
    print(f"Average score: {average:.2f}")
    print("Chart saved to assignment/data/scores_chart.png")


def main():
    scores = fetch_scores()
    plot_scores(scores)


if __name__ == "__main__":
    main()
