from Analyzer import detect_slow_query, show_performance_analysis, show_repeated_query_analysis
from Analyzer import save_query_history
from Analyzer import show_query_history
from Analyzer import show_query_status_chart
from Analyzer import show_execution_time_chart

import streamlit as st 
import pandas as pd 
import time 
from Database import get_connection

st.set_page_config(
    page_title="SQL Query Performance Analyzer",
    page_icon=":bar_chart:",
    layout="wide"
    )

st.title("SQL Query Performance Analyzer")

st.write("Execute SQL queries and analyze their performance.")

st.divider()

#SQL Query Editor
st.subheader("SQL Query Editor")

query = st.text_area(
    "Enter your SQL query here:",
    value = "SELECT * FROM orders WHERE Customer_Id = 101;",
    height=150
)

#Execute query button
if st.button("Run Query",type = "primary"):

    #Allow SELECT queries only for now

    cleaned_query = query.strip().rstrip(';')  # Remove any trailing semicolon

    if not cleaned_query.lower().startswith("select"):
        st.error("For now,only SELECT queries are allowed.")

    else:
        conn = None 
        cursor = None

        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Start measurment time 

            start_time = time.perf_counter()
            cursor.execute(query)

            results = cursor.fetchall()

            # Stop measuring time 
            end_time = time.perf_counter()

            execution_time = (end_time - start_time)* 1000  # Convert to milliseconds

            # Slow Query Detection
            result = detect_slow_query(execution_time)

            if result["status"] == "Slow Query":
                st.warning(f"⚠️ {result['message']}")
            else:
                st.success(f"✅ {result['message']}")

            st.info(f"Execution Time: {execution_time:.2f} ms")

            # Save Query History
            save_query_history(
                query,
                execution_time,
                result["status"]
            )

            # Get column names

            columns = [
                description[0]
                for description in cursor.description
            ]

            #Display performance
            st.success("Query executed successfully!")

            col1 , col2 = st.columns(2)

            col1.metric(
                "Execution Time",
                f"{execution_time:.2f} ms"
            )

            col2.metric(
                "Rows Returned",
                len(results)
            )

            #Display query results
            st.subheader("Query Results")
            df = pd.DataFrame(
                results,
                columns=columns
            )

            st.dataframe(
                df ,
                use_container_width=True
            )

        except Exception as e:
                st.error(f"Query Failed: {e}")

        finally:
            if cursor:
                cursor.close()

            if conn and conn.is_connected():
                conn.close()

st.divider()
show_performance_analysis()
show_query_history()
show_repeated_query_analysis()
show_query_status_chart()
show_execution_time_chart()