import streamlit as st
import pandas as pd
import re
from Database import get_connection
import matplotlib.pyplot as plt

def show_performance_analysis():

    st.title("SQL Performance Analysis")

    st.write(
        "Compare SQL query execution performance "
        "before and after indexing."
    )

    # Experimental observations
    without_index = [7.91, 9.21, 9.79, 6.94, 8.82]
    with_index = [2.27, 2.99, 1.93, 1.76, 3.41]

    # Calculate averages
    avg_without = sum(without_index) / len(without_index)
    avg_with = sum(with_index) / len(with_index)

    # Calculate performance improvement
    improvement = (
        (avg_without - avg_with) / avg_without
    ) * 100

    speedup = avg_without / avg_with

    st.divider()

    # Display performance metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Without Index",
        f"{avg_without:.2f} ms"
    )

    col2.metric(
        "With Index",
        f"{avg_with:.2f} ms"
    )

    col3.metric(
        "Performance Improvement",
        f"{improvement:.2f}%",
        delta=f"{speedup:.2f}x faster"
    )

    st.divider()

    # Comparison chart
    st.subheader("Execution Time Comparison")

    chart_data = pd.DataFrame({
        "Condition": ["Without Index", "With Index"],
        "Average Execution Time (ms)": [
            avg_without,
            avg_with
        ]
    })

    st.bar_chart(
        chart_data.set_index("Condition")
    )

    st.divider()

    # Detailed observations
    st.subheader("Benchmark Results")

    results = pd.DataFrame({
        "Test": [1, 2, 3, 4, 5],
        "Without Index (ms)": without_index,
        "With Index (ms)": with_index
    })

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # Summary
    st.subheader("Analysis Summary")

    st.success(
        f"Indexing improved average query execution "
        f"performance by {improvement:.2f}%."
    )

    st.write(
        f"Average execution time decreased from "
        f"{avg_without:.2f} ms to {avg_with:.2f} ms."
    )

    st.caption(
        "These results are based on your five manually "
        "recorded observations in each condition. "
        "They are experimental results, not live benchmarks."
    )

    st.divider()

    st.subheader("SQL Execution Plan Analyzer")

    customer_id = st.number_input(
        "Enter Customer ID",
        min_value=1,
        max_value=1000,
        value=100
    )

    if st.button("Analyze Execution Plan"):

        st.write("### Without Index")

        plan_without = get_execution_plan(
            customer_id,
            use_index=False
        )

        st.code(plan_without)

        st.write("### With Index")

        plan_with = get_execution_plan(
            customer_id,
            use_index=True
        )

        st.code(plan_with)
        st.subheader("Automatic Index Usage Detection")

        result_without = detect_index_usage(plan_without)
        result_with = detect_index_usage(plan_with)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Without Index")

            st.warning(result_without["status"])

            st.write("Access Method:", result_without["type"])

            st.caption(result_without["message"])

        with col2:
            st.markdown("### With Index")

            st.success(result_with["status"])

            st.write("Access Method:", result_with["type"])

            st.caption(result_with["message"])

        st.subheader("Automatic Performance Metrics")

        metrics_without = extract_performance_metrics(
            plan_without
        )

        metrics_with = extract_performance_metrics(
            plan_with
        )

        metrics_df = pd.DataFrame([
            {
                "Metric": key,
                "Without Index": value,
                "With Index": metrics_with[key]
            }
            for key, value in metrics_without.items()
        ])

        st.dataframe(
            metrics_df,
            use_container_width=True,
            hide_index=True
        )


def get_execution_plan(customer_id, use_index=True):

    mydb = get_connection()
    cursor = mydb.cursor()

    if use_index:
        query = """
        EXPLAIN ANALYZE
        SELECT * FROM orders
        WHERE Customer_Id = %s
        """
    else:
        query = """
        EXPLAIN ANALYZE
        SELECT * FROM orders
        IGNORE INDEX (idx_customer_id)
        WHERE Customer_Id = %s
        """

    cursor.execute(query, (customer_id,))

    result = cursor.fetchall()

    plan = "\n".join(str(row[0]) for row in result)

    cursor.close()
    mydb.close()

    return plan

def detect_index_usage(plan):

    plan_lower = plan.lower()

    if "index lookup" in plan_lower or "index range scan" in plan_lower:
        return {
            "status": "Index Used",
            "type": "Index Lookup",
            "message": "MySQL is using an index to retrieve records."
        }

    elif "table scan" in plan_lower:
        return {
            "status": "Table Scan",
            "type": "Full Table Scan",
            "message": "MySQL is scanning the entire table."
        }

    else:
        return {
            "status": "Unknown",
            "type": "Other Access Method",
            "message": "Unable to identify the access method."
        }

def extract_performance_metrics(plan):

    plan_lower = plan.lower()

    # Detect access method
    if "index lookup" in plan_lower:
        access_method = "Index Lookup"
    elif "table scan" in plan_lower:
        access_method = "Full Table Scan"
    else:
        access_method = "Other"

    # Extract all actual execution nodes
    nodes = re.findall(
        r"actual time=[\d.]+\.\.[\d.]+"
        r"\s+rows=(\d+)\s+loops=(\d+)",
        plan
    )

    # First node = final result in your current plans
    actual_rows = int(nodes[0][0]) if nodes else None

    # Last node = underlying scan/lookup in your current plans
    rows_examined = int(nodes[-1][0]) if nodes else None

    # Extract estimated rows
    estimated = re.findall(
        r"cost=[\d.]+\s+rows=([\d.]+)",
        plan
    )

    estimated_rows = float(estimated[0]) if estimated else None

    # Extract final node's execution time
    times = re.findall(
        r"actual time=[\d.]+\.\.([\d.]+)",
        plan
    )

    actual_time = float(times[0]) if times else None

    return {
        "Access Method": access_method,
        "Actual Time (ms)": actual_time,
        "Estimated Rows": estimated_rows,
        "Rows Examined": rows_examined,
        "Actual Rows Returned": actual_rows
    }

def detect_slow_query(execution_time, threshold=800):
    if execution_time >= threshold:
        return {
            "status": "Slow Query",
            "message": "This query is taking too much time."
        }

    else:
        return {
            "status": "Fast Query",
            "message": "Query performance is good."
        }

def save_query_history(sql_query, execution_time, query_status):

    mydb = get_connection()
    cursor = mydb.cursor()

    query = """
    INSERT INTO query_history
    (sql_query, execution_time, query_status)
    VALUES (%s, %s, %s)
    """

    values = (sql_query, execution_time, query_status)

    cursor.execute(query, values)
    mydb.commit()

    cursor.close()
    mydb.close()

def show_query_history():

    st.divider()
    st.subheader("Query Execution History")

    mydb = get_connection()

    query = """
    SELECT id, sql_query, execution_time,
           query_status, executed_at
    FROM query_history
    ORDER BY id DESC
    """

    df = pd.read_sql(query, mydb)
    mydb.close()

    st.subheader("Filter Query History")

    filter_status = st.selectbox(
        "Select Query Status",
        ["All Queries", "Fast Query", "Slow Query"]
    )

    if filter_status != "All Queries":
        df = df[df["query_status"] == filter_status]

    if not df.empty:

        total_queries = len(df)

        fast_queries = len(
            df[df["query_status"] == "Fast Query"]
        )

        slow_queries = len(
            df[df["query_status"] == "Slow Query"]
        )

        avg_execution_time = df["execution_time"].mean()

        st.subheader("Performance Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Queries", total_queries)
        col2.metric("Fast Queries", fast_queries)
        col3.metric("Slow Queries", slow_queries)

        col4.metric(
            "Average Execution Time",
            f"{avg_execution_time:.2f} ms"
        )

        st.subheader("Query History")
        st.dataframe(df, use_container_width=True)

    else:
        st.info("No query history available yet.")

def show_repeated_query_analysis():

    st.divider()
    st.subheader("Repeated Query Performance Analysis")

    mydb = get_connection()

    sql = """
    SELECT
        sql_query,
        COUNT(*) AS executions,
        ROUND(AVG(execution_time), 4) AS avg_time,
        MIN(execution_time) AS fastest_time,
        MAX(execution_time) AS slowest_time
    FROM query_history
    GROUP BY sql_query
    HAVING COUNT(*) > 1
    ORDER BY executions DESC
    """

    df = pd.read_sql(sql, mydb)
    mydb.close()

    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No repeated queries found yet.")

def show_query_status_chart():

    st.divider()
    st.subheader("Query Performance Distribution")

    mydb = get_connection()

    sql = """
    SELECT query_status, COUNT(*) AS total
    FROM query_history
    GROUP BY query_status
    """

    df = pd.read_sql(sql, mydb)
    mydb.close()

    if not df.empty:

        fig, ax = plt.subplots()

        ax.bar(
            df["query_status"],
            df["total"]
        )

        ax.set_xlabel("Query Status")
        ax.set_ylabel("Number of Queries")
        ax.set_title("Fast vs Slow Queries")

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.info("No query data available.")

def show_execution_time_chart():

    st.divider()
    st.subheader("Query Execution Time Analysis")

    mydb = get_connection()

    sql = """
    SELECT id, execution_time
    FROM query_history
    ORDER BY id ASC
    """

    df = pd.read_sql(sql, mydb)
    mydb.close()

    if not df.empty:

        fig, ax = plt.subplots()

        ax.plot(
            df["id"],
            df["execution_time"],
            marker="o"
        )

        ax.set_xlabel("Query Execution ID")
        ax.set_ylabel("Execution Time (ms)")
        ax.set_title("Execution Time Trend")

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.info("No execution data available.")