SQL Query Performance Analyzer

An interactive SQL performance analysis dashboard built using Python, MySQL, Pandas, and Streamlit.

Project Overview

SQL Query Performance Analyzer helps users understand and improve SQL query performance. It analyzes execution time, compares indexed and non-indexed queries, detects slow queries, and visualizes query execution statistics through an interactive dashboard.

Features

- SQL query execution using Python and MySQL.
- Query performance benchmarking.
- Index usage detection.
- SQL execution plan analysis using "EXPLAIN ANALYZE".
- Automatic slow query detection.
- Query execution history stored in MySQL.
- Repeated query performance analysis.
- Performance metrics and interactive visualizations.
- Query history filtering.

Technologies Used

- Python
- MySQL
- Streamlit
- Pandas
- Matplotlib
- MySQL Connector/Python

Project Structure

SQL-Query-Performance-Analyzer/
│
├── App.py
├── Analyzer.py
├── Database.py
├── Insert_Data.py
├── Requirements.txt
├── .gitignore
└── README.md

Installation and Setup

1. Clone the repository:

git clone https://github.com/vaneetverma33/SQL-Query-Performance-Analyzer.git

2. Navigate to the project directory:

cd SQL-Query-Performance-Analyzer

3. Install dependencies:

pip install -r Requirements.txt

4. Create the MySQL database and configure your local Streamlit secrets file.

5. Run the application:

streamlit run app.py

Learning Outcomes

- Understanding SQL indexing and query optimization.
- Analyzing MySQL execution plans.
- Connecting Python applications with MySQL.
- Building interactive dashboards using Streamlit.
- Measuring and comparing query execution performance.

Author

Vaneet Verma

GitHub: "@vaneetverma33" (https://github.com/vaneetverma33)

---

Developed as a practical project to explore SQL query optimization and database performance analysis.
