
import json

import pandas as pd
import plotly.express as px
import streamlit as st

from config import LLM_MODEL

from dashboard_utils import (
    load_baseline,
    load_generation_metadata,
    load_generated_tests,
    load_mutation_results,
    load_stability_results,
    load_stability_summary,
    load_repair_results,
    load_repair_dataframe,
    get_available_reports,
    coverage_dataframe
)

from dashboard_actions import (
    analyze_application,
    generate_application_tests,
    run_generated_tests
)


# ========================================
# PAGE CONFIGURATION
# ========================================

st.set_page_config(
    page_title="SmartOrder AI Testing",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ========================================
# SESSION STATE
# ========================================

defaults = {
    "context": None,
    "generated_data": None,
    "run_directory": None,
    "evaluation": None,
    "execution_attempted": False
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# ========================================
# CUSTOM CSS
# ========================================

st.markdown(
    """
    <style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: #1E293B;
        padding: 20px;
        border: 1px solid #334155;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        font-size: 30px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ========================================
# SIDEBAR
# ========================================

with st.sidebar:

    st.title("🛡️ SmartOrder")

    st.caption(
        "AI-Powered Integration Testing"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Project Analyzer",
            "AI Test Generation",
            "Test Execution",
            "Code Coverage",
            "Mutation Testing",
            "Stability Testing",
            "Automatic Repair",
            "Reports"
        ]
    )

    st.divider()

    st.subheader("LLM Configuration")

    st.write("Provider: Groq")

    st.code(LLM_MODEL)

    st.caption("Spring Boot · JUnit 5")

    st.caption("PostgreSQL · Testcontainers")

    st.divider()

    st.caption("Software Testing & Quality")

    st.caption("ENIS — Engineering Project")


# ========================================
# COMMON FUNCTIONS
# ========================================

def display_evaluation(evaluation):

    if not evaluation:

        st.info("No evaluation available.")

        return

    cols = st.columns(4)

    cols[0].metric(
        "Total Tests",
        evaluation.get("total_tests", "N/A")
    )

    cols[1].metric(
        "Passed",
        evaluation.get("passed", "N/A")
    )

    cols[2].metric(
        "Failures",
        evaluation.get("failures", "N/A")
    )

    cols[3].metric(
        "Errors",
        evaluation.get("errors", "N/A")
    )

    rate = evaluation.get("success_rate")

    duration = evaluation.get(
        "execution_time_seconds"
    )

    cols = st.columns(3)

    cols[0].metric(
        "Success Rate",
        f"{rate:.2f}%"
        if rate is not None else "N/A"
    )

    cols[1].metric(
        "Execution Time",
        f"{duration:.2f}s"
        if duration is not None else "N/A"
    )

    cols[2].metric(
        "Skipped",
        evaluation.get("skipped", "N/A")
    )

    if evaluation.get("build_success"):

        st.success("BUILD SUCCESS")

    else:

        st.error("BUILD FAILURE")


def display_coverage(evaluation):

    df = coverage_dataframe(evaluation)

    if df.empty:

        st.info("No coverage report available.")

        return

    fig = px.bar(
        df,
        x="Coverage",
        y="Metric",
        orientation="h",
        text="Coverage",
        color="Coverage",
        color_continuous_scale="Blues",
        range_x=[0, 100]
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%"
    )

    fig.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Coverage (%)",
        yaxis_title=None,
        height=400
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


# ========================================
# PAGE 1: OVERVIEW
# ========================================

if page == "Overview":

    st.title("Testing Overview")

    st.caption(
        "SmartOrder AI Integration Testing Platform"
    )

    baseline = load_baseline()

    repair = load_repair_results()

    summary = repair.get("summary", {})

    cols = st.columns(4)

    cols[0].metric(
        "AI Tests Passed",
        baseline.get("passed", "N/A")
    )

    cols[1].metric(
        "AI Tests Generated",
        baseline.get("total_tests", "N/A")
    )

    line = baseline.get(
        "coverage", {}
    ).get("LINE")

    cols[2].metric(
        "Line Coverage",
        f"{line:.2f}%"
        if line is not None else "N/A"
    )

    repair_rate = summary.get(
        "repair_success_rate"
    )

    cols[3].metric(
        "Repair Success Rate",
        f"{repair_rate:.2f}%"
        if repair_rate is not None else "N/A"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Baseline Code Coverage")

        display_coverage(baseline)

    with right:

        st.subheader("Repair Performance")

        df = load_repair_dataframe()

        if not df.empty:

            repair_df = df[
                df["case_id"] != "R06"
            ]

            fig = px.bar(
                repair_df,
                x="case_id",
                y="total_repair_time_seconds",
                color="case_id",
                text_auto=".2f"
            )

            fig.update_layout(
                showlegend=False,
                xaxis_title="Experiment",
                yaxis_title="Repair Time (s)"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("Repair benchmark unavailable.")

    st.subheader("Baseline Evaluation")

    display_evaluation(baseline)


# ========================================
# PAGE 2: PROJECT ANALYZER
# ========================================

elif page == "Project Analyzer":

    st.title("Project Analyzer")

    st.write(
        "Analyze the Spring Boot application "
        "and extract the LLM context."
    )

    if st.button(
        "Analyze Project",
        type="primary"
    ):

        try:

            with st.spinner(
                "Analyzing SmartOrder..."
            ):

                st.session_state.context = (
                    analyze_application()
                )

            st.success(
                "Project analyzed successfully."
            )

        except Exception as error:

            st.error(str(error))

    context = st.session_state.context

    if context:

        sources = context.get(
            "source_files", {}
        )

        cols = st.columns(3)

        cols[0].metric(
            "Java Source Files",
            len(sources)
        )

        cols[1].metric(
            "Context Characters",
            len(json.dumps(context))
        )

        cols[2].metric(
            "Project",
            context.get("project_name", "N/A")
        )

        tab1, tab2, tab3 = st.tabs([
            "Source Code",
            "Requirements",
            "Full Context"
        ])

        with tab1:

            if sources:

                selected = st.selectbox(
                    "Select Java file",
                    list(sources.keys())
                )

                st.code(
                    sources[selected],
                    language="java"
                )

        with tab2:

            st.json(
                context.get("requirements", {})
            )

        with tab3:

            st.json(context)

            st.download_button(
                "Download Project Context",
                json.dumps(
                    context,
                    indent=4
                ),
                "project_context.json",
                "application/json"
            )


# ========================================
# PAGE 3: AI TEST GENERATION
# ========================================

elif page == "AI Test Generation":

    st.title("AI Integration Test Generation")

    st.write(
        "Generate integration tests using "
        "the configured Groq language model."
    )

    st.info(
        f"Active model: {LLM_MODEL}"
    )

    if st.button(
        "Generate New Tests",
        type="primary"
    ):

        try:

            with st.spinner(
                "Generating integration tests..."
            ):

                context = analyze_application()

                data, directory = (
                    generate_application_tests(
                        context
                    )
                )

                st.session_state.context = context

                st.session_state.generated_data = data

                st.session_state.run_directory = (
                    directory
                )

                st.session_state.evaluation = None

                st.session_state.execution_attempted = (
                    False
                )

            st.success(
                "Tests generated successfully."
            )

        except Exception as error:

            st.error(str(error))

    data = st.session_state.generated_data

    if data:

        st.caption("Current dashboard generation")

    else:

        data = load_generated_tests()

        st.caption("Archived EXP-01 generation")

    if data:

        scenarios = data.get("scenarios", [])

        files = data.get("files", [])

        cols = st.columns(2)

        cols[0].metric(
            "Generated Scenarios",
            len(scenarios)
        )

        cols[1].metric(
            "Java Test Files",
            len(files)
        )

        tab1, tab2, tab3 = st.tabs([
            "Test Scenarios",
            "Generated Java Code",
            "Generation Metadata"
        ])

        with tab1:

            st.dataframe(
                pd.DataFrame(scenarios),
                use_container_width=True
            )

        with tab2:

            for file in files:

                with st.expander(
                    file["filename"],
                    expanded=True
                ):

                    st.code(
                        file["content"],
                        language="java"
                    )

                    st.download_button(
                        "Download Java File",
                        file["content"],
                        file["filename"],
                        key=file["filename"]
                    )

        with tab3:

            directory = (
                st.session_state.run_directory
            )

            if directory:

                path = (
                    directory /
                    "generation_metadata.json"
                )

                if path.exists():

                    st.json(
                        json.loads(
                            path.read_text(
                                encoding="utf-8"
                            )
                        )
                    )

            else:

                st.json(
                    load_generation_metadata()
                )


# ========================================
# PAGE 4: TEST EXECUTION
# ========================================

elif page == "Test Execution":

    st.title("Integration Test Execution")

    st.warning(
        "Docker Desktop must be running. "
        "Review all generated Java code "
        "before executing the tests."
    )

    data = st.session_state.generated_data

    if not data:

        st.info(
            "Generate a new test suite from "
            "the AI Test Generation page first."
        )

    else:

        for file in data.get("files", []):

            with st.expander(
                file["filename"]
            ):

                st.code(
                    file["content"],
                    language="java"
                )

        reviewed = st.checkbox(
            "I reviewed the generated Java code "
            "and approve its execution."
        )

        if st.button(
            "Validate and Execute Tests",
            type="primary",
            disabled=(
                not reviewed
                or st.session_state.execution_attempted
            )
        ):

            st.session_state.execution_attempted = True

            try:

                with st.spinner(
                    "Running Maven and Testcontainers..."
                ):

                    evaluation = run_generated_tests(
                        data,
                        st.session_state.run_directory
                    )

                    st.session_state.evaluation = (
                        evaluation
                    )

            except Exception as error:

                st.error(str(error))

                st.info(
                    "Review the error and generate "
                    "a new run before retrying."
                )

    evaluation = st.session_state.evaluation

    if evaluation:

        display_evaluation(evaluation)

        st.subheader("Code Coverage")

        display_coverage(evaluation)

        directory = (
            st.session_state.run_directory
        )

        log_file = directory / "execution.log"

        if log_file.exists():

            log = log_file.read_text(
                encoding="utf-8",
                errors="replace"
            )

            with st.expander("Maven Execution Logs"):

                st.code(log, language="text")

            st.download_button(
                "Download Execution Logs",
                log,
                "execution.log"
            )


# ========================================
# PAGE 5: CODE COVERAGE
# ========================================

elif page == "Code Coverage":

    st.title("JaCoCo Code Coverage")

    source = st.radio(
        "Evaluation source",
        [
            "Original EXP-01",
            "Current Dashboard Run"
        ],
        horizontal=True
    )

    evaluation = (
        load_baseline()
        if source == "Original EXP-01"
        else st.session_state.evaluation
    )

    display_coverage(evaluation or {})


# ========================================
# PAGE 6: MUTATION TESTING
# ========================================

elif page == "Mutation Testing":

    st.title("Mutation Testing")

    st.write(
        "Evaluate the fault-detection "
        "capabilities of integration tests."
    )

    data = load_mutation_results()

    if data:

        st.subheader(
            "Latest Archived Mutation Campaign"
        )

        st.json(data)

        st.download_button(
            "Download Mutation Results",
            json.dumps(data, indent=4),
            "mutation_results.json",
            "application/json"
        )

    else:

        st.warning(
            "No mutation results found."
        )

    st.info(
        "Killed, survived and unresolved mutants "
        "must be reported separately."
    )


# ========================================
# PAGE 7: STABILITY TESTING
# ========================================

elif page == "Stability Testing":

    st.title("Stability Testing")

    st.write(
        "Compare repeated executions "
        "of manual and AI-generated tests."
    )

    df = load_stability_summary()

    if not df.empty:

        st.subheader("Stability Summary")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        numeric_columns = list(
            df.select_dtypes(
                include="number"
            ).columns
        )

        if numeric_columns:

            metric = st.selectbox(
                "Select metric",
                numeric_columns
            )

            labels = (
                df["suite"].astype(str)
                if "suite" in df.columns
                else df.iloc[:, 0].astype(str)
            )

            chart_df = pd.DataFrame({
                "Suite": labels,
                "Value": df[metric]
            })

            fig = px.bar(
                chart_df,
                x="Suite",
                y="Value",
                color="Suite",
                text_auto=".2f"
            )

            fig.update_layout(
                showlegend=False,
                yaxis_title=metric
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:

        st.warning(
            "Stability summary CSV not found."
        )

    data = load_stability_results()

    if data:

        with st.expander(
            "Complete Stability Results"
        ):

            st.json(data)


# ========================================
# PAGE 8: AUTOMATIC REPAIR
# ========================================

elif page == "Automatic Repair":

    st.title("Automatic Repair Loop")

    data = load_repair_results()

    if not data:

        st.warning(
            "Repair benchmark not found."
        )

    else:

        summary = data.get("summary", {})

        cols = st.columns(4)

        cols[0].metric(
            "Repair Success Rate",
            f"{summary.get('repair_success_rate', 0)}%"
        )

        cols[1].metric(
            "Successful Repairs",
            summary.get("successful_repairs", 0)
        )

        cols[2].metric(
            "Average Attempts",
            summary.get("average_repair_attempts", 0)
        )

        cols[3].metric(
            "Average Repair Time",
            f"{summary.get('average_repair_time_seconds', 0):.3f}s"
        )

        cols = st.columns(3)

        cols[0].metric(
            "Total Tokens",
            summary.get("total_repair_tokens", 0)
        )

        cols[1].metric(
            "Total Experiments",
            summary.get("total_experiments", 0)
        )

        cols[2].metric(
            "Successful Controls",
            summary.get("successful_controls", 0)
        )

        df = load_repair_dataframe()

        if not df.empty:

            st.subheader("Experiment Results")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            repair_df = df[
                df["case_id"] != "R06"
            ]

            left, right = st.columns(2)

            with left:

                fig = px.bar(
                    repair_df,
                    x="case_id",
                    y="total_repair_time_seconds",
                    color="case_id",
                    text_auto=".3f",
                    title="Repair Latency"
                )

                fig.update_layout(
                    showlegend=False,
                    yaxis_title="Seconds"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with right:

                fig = px.bar(
                    repair_df,
                    x="case_id",
                    y="total_repair_tokens",
                    color="case_id",
                    text_auto=True,
                    title="Token Consumption"
                )

                fig.update_layout(
                    showlegend=False,
                    yaxis_title="Tokens"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        st.subheader("Repair Experiment Details")

        for experiment in data.get(
            "experiments", []
        ):

            case_id = experiment.get("case_id")

            case_name = experiment.get("case_name")

            with st.expander(
                f"{case_id} — {case_name}"
            ):

                if experiment.get(
                    "experiment_passed"
                ):

                    st.success(
                        "Experiment objective achieved"
                    )

                else:

                    st.error(
                        "Experiment objective not achieved"
                    )

                st.json(experiment)

        controls = [
            exp
            for exp in data.get("experiments", [])
            if exp.get("case_id") == "R06"
        ]

        if controls:

            control = controls[-1]

            if (
                control.get("experiment_passed")
                and control.get("repair_attempts") == 0
                and control.get("final_status")
                == "MANUAL_REVIEW_REQUIRED"
            ):

                st.success(
                    "R06: Assertion failure detected. "
                    "Automatic repair correctly blocked."
                )

            else:

                st.warning(
                    "R06 protection requires review."
                )


# ========================================
# PAGE 9: REPORTS
# ========================================

elif page == "Reports":

    st.title("Experimental Reports")

    reports = get_available_reports()

    if not reports:

        st.info("No reports found.")

    else:

        selected = st.selectbox(
            "Select Report",
            reports,
            format_func=lambda path: str(path)
        )

        if selected.suffix == ".json":

            st.json(
                json.loads(
                    selected.read_text(
                        encoding="utf-8-sig"
                    )
                )
            )

        elif selected.suffix == ".csv":

            st.dataframe(
                pd.read_csv(selected),
                use_container_width=True
            )

        else:

            st.code(
                selected.read_text(
                    encoding="utf-8",
                    errors="replace"
                ),
                language="text"
            )

        st.download_button(
            "Download Selected Report",
            selected.read_bytes(),
            selected.name
        )


# ========================================
# FOOTER
# ========================================

st.divider()

st.caption(
    "SmartOrder AI Testing Platform | "
    "Software Testing & Quality | ENIS"
)
