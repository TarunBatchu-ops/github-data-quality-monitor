import streamlit as st
import json
import os
from github_data_quality import GitHubDataQualityAnalyzer
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="GitHub Data Quality Monitor", layout="wide")

st.title("🔍 GitHub Data Quality Monitor")
st.markdown("Analyze data quality metrics from GitHub repositories - issues, commits, and more.")

# Sidebar for input
with st.sidebar:
    st.header("Repository Analysis")
    owner = st.text_input("Repository Owner", value="kubernetes")
    repo = st.text_input("Repository Name", value="kubernetes")

    token = st.text_input("GitHub Token (optional, for higher rate limits)", type="password")

    analyze_button = st.button("Analyze Repository", type="primary")

# Main content
if analyze_button:
    with st.spinner(f"Analyzing {owner}/{repo}..."):
        try:
            analyzer = GitHubDataQualityAnalyzer(token=token if token else None)
            report = analyzer.generate_report(owner, repo)
            st.session_state.report = report
        except Exception as e:
            st.error(f"Error analyzing repository: {e}")

# Display report if it exists
if "report" in st.session_state:
    report = st.session_state.report

    # Overall score
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Overall Quality Score", f"{report['overall_quality_score']:.0f}/100")
    with col2:
        st.metric("Stars", report["repo_stats"]["stars"])
    with col3:
        st.metric("Forks", report["repo_stats"]["forks"])
    with col4:
        st.metric("Open Issues", report["repo_stats"]["open_issues"])

    st.divider()

    # Issues Analysis
    st.header("📋 Issues Analysis")
    issues_analysis = report["analyses"]["issues"]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Issues", issues_analysis["total_records"])
    with col2:
        st.metric("Quality Score", f"{issues_analysis['quality_score']}/100")
    with col3:
        st.metric("Unique Titles", issues_analysis["columns"]["title"]["cardinality"])

    # Issues quality flags
    if issues_analysis["flags"]:
        st.subheader("⚠️ Issues Flags")
        for flag in issues_analysis["flags"]:
            severity_color = {"high": "🔴", "medium": "🟡", "low": "🟢"}
            st.write(f"{severity_color.get(flag['severity'], '⚪')} **{flag['severity'].upper()}**: {flag['message']}")

    # Issues metrics visualization
    col1, col2 = st.columns(2)
    with col1:
        state_dist = issues_analysis["columns"]["state"]["distribution"]
        fig = go.Figure(data=[go.Bar(x=list(state_dist.keys()), y=list(state_dist.values()))])
        fig.update_layout(title="Issue State Distribution", xaxis_title="State", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        metrics = {
            "Assigned": issues_analysis["columns"]["assignee"]["assigned_pct"],
            "Unassigned": 100 - issues_analysis["columns"]["assignee"]["assigned_pct"],
        }
        fig = go.Figure(data=[go.Pie(labels=list(metrics.keys()), values=list(metrics.values()))])
        fig.update_layout(title="Assignment Rate")
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Commits Analysis
    st.header("🔗 Commits Analysis")
    commits_analysis = report["analyses"]["commits"]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Commits", commits_analysis["total_records"])
    with col2:
        st.metric("Quality Score", f"{commits_analysis['quality_score']}/100")
    with col3:
        st.metric("Unique Authors", commits_analysis["columns"]["author_name"]["unique_authors"])

    # Commits quality flags
    if commits_analysis["flags"]:
        st.subheader("⚠️ Commits Flags")
        for flag in commits_analysis["flags"]:
            severity_color = {"high": "🔴", "medium": "🟡", "low": "🟢"}
            st.write(f"{severity_color.get(flag['severity'], '⚪')} **{flag['severity'].upper()}**: {flag['message']}")

    # Raw metrics
    with st.expander("📊 View Raw Metrics"):
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Issues Metrics")
            st.json(issues_analysis["columns"])
        with col2:
            st.subheader("Commits Metrics")
            st.json(commits_analysis["columns"])

    # Download report
    report_json = json.dumps(report, indent=2)
    st.download_button(
        label="Download Full Report (JSON)",
        data=report_json,
        file_name=f"{owner}_{repo}_quality_report.json",
        mime="application/json"
    )

else:
    st.info("👈 Enter a repository name in the sidebar and click 'Analyze Repository' to get started!")

    # Show example repositories
    st.subheader("Try these popular repos:")
    examples = [
        ("kubernetes", "kubernetes"),
        ("torvalds", "linux"),
        ("facebook", "react"),
        ("python", "cpython"),
    ]

    for owner, repo in examples:
        st.caption(f"`{owner}/{repo}`")
