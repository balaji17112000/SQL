"""
Pandas Data Processing Script
Author: Example for Enterprise Data Processing

Demonstrates:
- Data cleaning
- GroupBy & aggregation
- Joins & merges
- Date handling
- Chunk-style thinking
"""

import pandas as pd


def load_data():
    employees = pd.DataFrame({
        "emp_id": [1, 2, 3, 4, 5],
        "name": ["Alice", "Bob", "Charlie", "David", "Eva"],
        "dept_id": [10, 20, 10, 30, 20],
        "salary": ["50000", "70000", None, "90000", "invalid"],
        "join_date": ["2022-01-10", "2021-03-15", "2023-06-01", "2020-09-12", "2024-02-01"]
    })

    departments = pd.DataFrame({
        "dept_id": [10, 20, 30],
        "dept_name": ["Engineering", "HR", "Finance"]
    })

    return employees, departments


def clean_employees(df):
    """
    Cleans employee data
    """
    df = df.copy()

    # Standardize column names
    df.columns = df.columns.str.lower()

    # Convert salary to numeric (invalid → NaN)
    df["salary"] = pd.to_numeric(df["salary"], errors="coerce")

    # Handle missing salary
    df["salary"].fillna(df["salary"].median(), inplace=True)

    # Convert join_date to datetime
    df["join_date"] = pd.to_datetime(df["join_date"])

    return df


def enrich_data(emp_df, dept_df):
    """
    Joins employee and department data
    """
    return pd.merge(emp_df, dept_df, on="dept_id", how="left")


def aggregate_metrics(df):
    """
    GroupBy and aggregation
    """
    return (
        df.groupby("dept_name")
          .agg(
              employee_count=("emp_id", "count"),
              avg_salary=("salary", "mean"),
              max_salary=("salary", "max")
          )
          .reset_index()
    )


def add_experience_column(df):
    """
    Derived column using vectorized date operations
    """
    today = pd.Timestamp.today()
    df["experience_years"] = ((today - df["join_date"]).dt.days / 365).round(1)
    return df


def validate_data(df):
    """
    Basic data validation
    """
    assert df["salary"].min() >= 0, "Salary cannot be negative"
    assert df["dept_name"].isna().sum() == 0, "Missing department mapping"


def main():
    employees, departments = load_data()

    employees = clean_employees(employees)
    employees = enrich_data(employees, departments)
    employees = add_experience_column(employees)

    validate_data(employees)

    dept_summary = aggregate_metrics(employees)

    print("Cleaned & Enriched Employee Data:\n", employees)
    print("\nDepartment Summary:\n", dept_summary)


if __name__ == "__main__":
    main()