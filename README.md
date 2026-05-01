# GitHub Data Quality Monitor 📊

A tool that analyzes GitHub repositories and generates data quality reports on issues, commits, and repository metadata. Identify data inconsistencies, missing information, and quality metrics across your GitHub data.

## Features

✨ **Comprehensive Data Quality Analysis**
- Analyze issues: null rates, assignment coverage, labeling consistency
- Analyze commits: message quality, author information completeness
- Detect data anomalies and generate quality scores (0-100)

📈 **Interactive Dashboard**
- Real-time visualization of quality metrics
- Distribution charts, quality flags, and detailed breakdowns
- Export reports as JSON for further analysis

🔐 **GitHub API Integration**
- Works with any public repository
- Optional token support for higher rate limits (60 req/hr → 5000 req/hr)

🚀 **Production-Ready**
- Clean, modular Python code
- Deployed on Streamlit Cloud (free, serverless)
- Easily customizable for private repos

---

## Installation

### Prerequisites
- Python 3.8+
- pip

### Local Setup

```bash
git clone https://github.com/yourusername/github-data-quality-monitor.git
cd github-data-quality-monitor

# Install dependencies
pip install -r requirements.txt

# Run the Streamlit app
streamlit run streamlit_app.py
```

The app will open at `http://localhost:8501`

### With GitHub Token (Recommended)

To avoid rate limiting, provide a GitHub personal access token:

```bash
export GITHUB_TOKEN="your_token_here"
streamlit run streamlit_app.py
```

Get a free token: https://github.com/settings/tokens (no scopes needed, read-only access)

---

## Usage

### Web Dashboard

1. Navigate to the app
2. Enter repository owner and name (e.g., `kubernetes`, `kubernetes`)
3. Optionally provide your GitHub token
4. Click "Analyze Repository"
5. View quality scores, flags, and metrics
6. Download the JSON report

### Command Line (Python Script)

```python
from github_data_quality import GitHubDataQualityAnalyzer

analyzer = GitHubDataQualityAnalyzer(token="your_token")
report = analyzer.generate_report("owner", "repo_name")

# Save to file
analyzer.save_report(report, "report.json")
```

---

## What Gets Analyzed?

### Issues Dataset
- **Null rates**: Title, description, assignee coverage
- **Quality metrics**: Average labels per issue, assignment percentage
- **Cardinality**: Unique titles and IDs
- **Flags**: Missing descriptions, unassigned issues, poor labeling

### Commits Dataset
- **Null rates**: Commit messages, author information
- **Quality metrics**: Average message length, unique contributors
- **Anomalies**: Very short commit messages, missing author details
- **Flags**: Incomplete author info, low-quality messages

### Repository Metadata
- Stars, forks, open issues
- Overall quality score (average of issues + commits scores)

---

## Sample Output

```json
{
  "timestamp": "2024-04-30T12:34:56",
  "repository": "kubernetes/kubernetes",
  "overall_quality_score": 87.5,
  "analyses": {
    "issues": {
      "total_records": 100,
      "quality_score": 85,
      "columns": {
        "title": {"nulls": 0, "cardinality": 98},
        "body": {"nulls": 8, "avg_length": 342},
        "assignee": {"assigned_pct": 72.5}
      },
      "flags": [
        {"severity": "low", "message": "8% of issues missing descriptions"}
      ]
    },
    "commits": {
      "total_records": 100,
      "quality_score": 90,
      "columns": {
        "message": {"nulls": 0, "avg_length": 58},
        "author_name": {"nulls": 0, "unique_authors": 24}
      },
      "flags": []
    }
  }
}
```

---

## Example: Analyze Multiple Repos

```bash
python github_data_quality.py
```

This runs a pre-configured analysis on popular repos:
- `kubernetes/kubernetes` - Container orchestration platform
- `torvalds/linux` - Linux kernel
- `facebook/react` - React framework

Outputs individual reports + combined summary.

---

## Why This Matters

Data quality is often overlooked in development workflows. This tool helps:

- **Identify data problems early**: Catch missing descriptions, unassigned issues before they compound
- **Track repo health**: Quality scores over time show team discipline
- **Improve processes**: Enforce labeling standards, ensure issues are assigned
- **Support data-driven decisions**: Export metrics for further analysis

GitHub data is a goldmine for understanding development practices—this tool makes it actionable.

---

## Deployment

### Deploy to Streamlit Cloud (Free)

1. Push code to GitHub
2. Go to https://share.streamlit.io
3. Connect your GitHub repo
4. Select `streamlit_app.py` as the main file
5. Deploy (takes 2 minutes)

Your app will be live at `https://share.streamlit.io/yourusername/github-data-quality-monitor`

### Deploy Elsewhere

Works on any platform that supports Python + Streamlit:
- Heroku (with Procfile)
- Railway
- Fly.io
- Docker + any cloud (GCP, AWS, Azure)

---

## Tech Stack

- **Python 3.8+** - Core language
- **Pandas** - Data manipulation and analysis
- **Requests** - GitHub API calls
- **Plotly** - Interactive charts
- **Streamlit** - Web dashboard (no frontend code needed!)

---

## Limitations

- Analyzes up to 100 issues and 100 commits per repo (configurable)
- Requires public GitHub repository
- GitHub API rate limit: 60 requests/hour (unauthenticated) or 5000/hour (with token)
- Real-time analysis only (no historical trending yet)

---

## Future Enhancements

- [ ] Historical trending (track quality score over time)
- [ ] Private repository support (with auth)
- [ ] Custom quality rule definitions
- [ ] Team/organization-wide analysis
- [ ] Pull request quality metrics
- [ ] Integration with GitHub Actions for automated reports

---

## Contributing

Contributions welcome! Ideas:

- Add PR analysis
- Custom metric definitions
- Performance optimizations
- Additional data sources (GitLab, Gitea, etc.)

---

## License

MIT License - see LICENSE file

---

## Contact

Built for understanding how data quality impacts development workflows.

Questions? Open an issue or reach out!
