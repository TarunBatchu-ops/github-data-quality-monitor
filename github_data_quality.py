import os
import json
from datetime import datetime, UTC
import requests
import pandas as pd
import numpy as np
from collections import defaultdict

class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.int64, np.int32, np.float64, np.float32)):
            return obj.item()
        return super().default(obj)

class GitHubDataQualityAnalyzer:
    """Analyzes data quality of GitHub repositories and activity."""

    def __init__(self, token=None):
        """Initialize with optional GitHub token for higher rate limits."""
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.headers = {}
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
        self.headers["Accept"] = "application/vnd.github.v3+json"

    def fetch_repo_issues(self, owner, repo, limit=100):
        """Fetch issues from a GitHub repository."""
        issues = []
        url = f"https://api.github.com/repos/{owner}/{repo}/issues"
        params = {"state": "all", "per_page": 100}

        page = 1
        while len(issues) < limit:
            params["page"] = page
            response = requests.get(url, headers=self.headers, params=params)
            if response.status_code != 200:
                print(f"Error fetching issues: {response.status_code}")
                break
            data = response.json()
            if not data:
                break
            issues.extend(data)
            page += 1
            if len(issues) >= limit:
                break

        return issues[:limit]

    def fetch_repo_commits(self, owner, repo, limit=100):
        """Fetch commits from a GitHub repository."""
        commits = []
        url = f"https://api.github.com/repos/{owner}/{repo}/commits"
        params = {"per_page": 100}

        page = 1
        while len(commits) < limit:
            params["page"] = page
            response = requests.get(url, headers=self.headers, params=params)
            if response.status_code != 200:
                print(f"Error fetching commits: {response.status_code}")
                break
            data = response.json()
            if not data:
                break
            commits.extend(data)
            page += 1
            if len(commits) >= limit:
                break

        return commits[:limit]

    def fetch_repo_info(self, owner, repo):
        """Fetch repository metadata."""
        url = f"https://api.github.com/repos/{owner}/{repo}"
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            return response.json()
        return None

    def analyze_issues(self, issues):
        """Analyze data quality of issues dataset."""
        if not issues:
            return {"error": "No issues found"}

        df = pd.DataFrame([
            {
                "id": issue.get("id"),
                "number": issue.get("number"),
                "title": issue.get("title"),
                "body": issue.get("body"),
                "state": issue.get("state"),
                "labels": len(issue.get("labels", [])),
                "assignee": issue.get("assignee") is not None,
                "milestone": issue.get("milestone") is not None,
                "created_at": issue.get("created_at"),
                "updated_at": issue.get("updated_at"),
            }
            for issue in issues
        ])

        analysis = {
            "dataset": "issues",
            "total_records": len(df),
            "columns": {
                "id": {"nulls": df["id"].isna().sum(), "cardinality": df["id"].nunique()},
                "title": {"nulls": df["title"].isna().sum(), "cardinality": df["title"].nunique()},
                "body": {"nulls": df["body"].isna().sum(), "avg_length": df["body"].str.len().mean()},
                "state": {"nulls": df["state"].isna().sum(), "distribution": df["state"].value_counts().to_dict()},
                "labels": {"nulls": df["labels"].isna().sum(), "avg_count": df["labels"].mean()},
                "assignee": {"nulls": (~df["assignee"]).sum(), "assigned_pct": (df["assignee"].sum() / len(df) * 100)},
                "milestone": {"nulls": (~df["milestone"]).sum(), "milestone_pct": (df["milestone"].sum() / len(df) * 100)},
            },
            "quality_score": 0,
            "flags": []
        }

        # Calculate quality score and flags
        score = 100

        if df["body"].isna().sum() > len(df) * 0.3:
            analysis["flags"].append({"severity": "high", "message": f"{df['body'].isna().sum()} issues missing descriptions (body is null)"})
            score -= 20

        if df["assignee"].sum() < len(df) * 0.5:
            analysis["flags"].append({"severity": "medium", "message": f"Only {df['assignee'].sum() / len(df) * 100:.1f}% of issues assigned"})
            score -= 10

        if df["labels"].mean() < 0.5:
            analysis["flags"].append({"severity": "low", "message": "Average of only {:.1f} labels per issue".format(df["labels"].mean())})
            score -= 5

        analysis["quality_score"] = max(0, score)
        return analysis

    def analyze_commits(self, commits):
        """Analyze data quality of commits dataset."""
        if not commits:
            return {"error": "No commits found"}

        df = pd.DataFrame([
            {
                "sha": commit.get("sha"),
                "message": commit.get("commit", {}).get("message"),
                "author_name": commit.get("commit", {}).get("author", {}).get("name"),
                "author_email": commit.get("commit", {}).get("author", {}).get("email"),
                "author_date": commit.get("commit", {}).get("author", {}).get("date"),
                "committer_name": commit.get("commit", {}).get("committer", {}).get("name"),
                "comment_count": commit.get("commit", {}).get("comment_count", 0),
            }
            for commit in commits
        ])

        analysis = {
            "dataset": "commits",
            "total_records": len(df),
            "columns": {
                "sha": {"nulls": df["sha"].isna().sum(), "cardinality": df["sha"].nunique()},
                "message": {"nulls": df["message"].isna().sum(), "avg_length": df["message"].str.len().mean()},
                "author_name": {"nulls": df["author_name"].isna().sum(), "unique_authors": df["author_name"].nunique()},
                "author_email": {"nulls": df["author_email"].isna().sum(), "cardinality": df["author_email"].nunique()},
                "comment_count": {"nulls": df["comment_count"].isna().sum(), "avg_comments": df["comment_count"].mean()},
            },
            "quality_score": 0,
            "flags": []
        }

        # Calculate quality score and flags
        score = 100

        if df["message"].isna().sum() > 0:
            analysis["flags"].append({"severity": "high", "message": f"{df['message'].isna().sum()} commits missing messages"})
            score -= 25

        if df["author_name"].isna().sum() > len(df) * 0.1:
            analysis["flags"].append({"severity": "medium", "message": f"{df['author_name'].isna().sum()} commits missing author name"})
            score -= 10

        short_messages = (df["message"].str.len() < 10).sum()
        if short_messages > len(df) * 0.2:
            analysis["flags"].append({"severity": "low", "message": f"{short_messages} commits have very short messages (<10 chars)"})
            score -= 5

        analysis["quality_score"] = max(0, score)
        return analysis

    def generate_report(self, owner, repo):
        """Generate comprehensive quality report for a repository."""
        print(f"Analyzing {owner}/{repo}...")

        repo_info = self.fetch_repo_info(owner, repo)
        issues = self.fetch_repo_issues(owner, repo, limit=100)
        commits = self.fetch_repo_commits(owner, repo, limit=100)

        report = {
            "timestamp": datetime.now(UTC).isoformat(),
            "repository": f"{owner}/{repo}",
            "repo_stats": {
                "stars": repo_info.get("stargazers_count") if repo_info else None,
                "forks": repo_info.get("forks_count") if repo_info else None,
                "open_issues": repo_info.get("open_issues_count") if repo_info else None,
            },
            "analyses": {
                "issues": self.analyze_issues(issues),
                "commits": self.analyze_commits(commits),
            }
        }

        # Calculate overall score
        issue_score = report["analyses"]["issues"].get("quality_score", 0)
        commit_score = report["analyses"]["commits"].get("quality_score", 0)
        report["overall_quality_score"] = (issue_score + commit_score) / 2

        return report

    def save_report(self, report, filename="report.json"):
        """Save report to JSON file."""
        with open(filename, "w") as f:
            json.dump(report, f, indent=2, cls=NumpyEncoder)
        print(f"Report saved to {filename}")


if __name__ == "__main__":
    # Example usage
    analyzer = GitHubDataQualityAnalyzer()

    # Analyze popular repos
    repos = [
        ("torvalds", "linux"),
        ("kubernetes", "kubernetes"),
        ("facebook", "react"),
    ]

    all_reports = []
    for owner, repo in repos:
        try:
            report = analyzer.generate_report(owner, repo)
            all_reports.append(report)
            analyzer.save_report(report, f"{owner}_{repo}_quality_report.json")
        except Exception as e:
            print(f"Error analyzing {owner}/{repo}: {e}")

    # Save combined report
    with open("github_quality_analysis.json", "w") as f:
        json.dump(all_reports, f, indent=2, cls=NumpyEncoder)
    print("All reports saved!")
