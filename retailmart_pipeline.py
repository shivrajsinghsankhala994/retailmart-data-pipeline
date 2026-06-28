# RetailMart Pvt. Ltd. - Data Engineering Assignment

import pandas as pd
import numpy as np
import sqlite3


# creating sample csv files with some missing values and duplicate rows
def create_sample_data():

    sales_data = pd.DataFrame({
        'sale_id':    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 3, 7],
        'store_id':   [101, 102, 103, 101, 104, 102, 103, 104, 101, 102, 103, 104, 103, 103],
        'product_id': [201, 202, 203, 204, 201, 203, 202, 204, 203, 201, 204, 202, 203, 202],
        'quantity':   [2, None, 5, 3, None, 4, 2, 1, 6, 3, None, 2, 5, 2],
        'sale_date':  ['2024-01-01', '2024-01-01', '2024-01-02', '2024-01-02',
                       '2024-01-03', '2024-01-03', '2024-01-04', '2024-01-04',
                       '2024-01-05', '2024-01-05', '2024-01-06', '2024-01-06',
                       '2024-01-02', '2024-01-04'],
        'amount':     [500, 300, None, 750, 400, None, 600, 200, 900, 450, 350, 250, None, 600]
    })

    products_data = pd.DataFrame({
        'product_id':   [201, 202, 203, 204],
        'product_name': ['Laptop', 'Mouse', 'Keyboard', 'Monitor'],
        'category':     ['Electronics', 'Accessories', 'Accessories', 'Electronics'],
        'price':        [45000.0, 800.0, 1500.0, 12000.0]
    })

    stores_data = pd.DataFrame({
        'store_id':   [101, 102, 103, 104],
        'store_name': ['RetailMart Delhi', 'RetailMart Mumbai', 'RetailMart Bangalore', 'RetailMart Jaipur'],
        'city':       ['Delhi', 'Mumbai', 'Bangalore', 'Jaipur'],
        'region':     ['North', 'West', 'South', 'North']
    })

    sales_data.to_csv('sales_data.csv', index=False)
    products_data.to_csv('products.csv', index=False)
    stores_data.to_csv('stores.csv', index=False)

    print("Sample CSV files created successfully.\n")


# Task 1 - loading all three csv files and checking for missing values
def task1_data_ingestion():
    print("--- Task 1: Data Ingestion ---\n")

    sales_df = pd.read_csv('sales_data.csv')
    products_df = pd.read_csv('products.csv')
    stores_df = pd.read_csv('stores.csv')

    print("sales_data.csv")
    print("Shape:", sales_df.shape)
    print(sales_df.head(), "\n")

    print("products.csv")
    print("Shape:", products_df.shape)
    print(products_df.head(), "\n")

    print("stores.csv")
    print("Shape:", stores_df.shape)
    print(stores_df.head(), "\n")

    print("Missing values in sales_data:")
    print(sales_df.isnull().sum())

    print("\nMissing values in products:")
    print(products_df.isnull().sum())

    print("\nMissing values in stores:")
    print(stores_df.isnull().sum())

    return sales_df, products_df, stores_df


# Task 2 - cleaning the sales data
def task2_data_cleaning(sales_df):
    print("\n--- Task 2: Data Cleaning ---\n")

    # removing duplicate rows
    duplicates = sales_df.duplicated().sum()
    sales_df = sales_df.drop_duplicates().copy()
    print(f"Duplicates found and removed: {duplicates}")
    print("Shape after removing duplicates:", sales_df.shape)

    # filling missing quantity with 0 and dropping rows where amount is null
    sales_df['quantity'] = sales_df['quantity'].fillna(0)
    sales_df = sales_df.dropna(subset=['amount'])
    print("\nMissing quantity filled with 0.")
    print("Rows with null amount dropped.")
    print("Cleaned DataFrame shape:", sales_df.shape)

    # converting sale_date to datetime and amount to float
    sales_df['sale_date'] = pd.to_datetime(sales_df['sale_date'])
    sales_df['amount'] = sales_df['amount'].astype(float)
    print("\nData types after conversion:")
    print(sales_df.dtypes)

    return sales_df


# Task 3 - merging dataframes and adding total_revenue column
def task3_data_transformation(sales_df, products_df, stores_df):
    print("\n--- Task 3: Data Transformation ---\n")

    merged_df = sales_df.merge(stores_df, on='store_id', how='left')
    merged_df = merged_df.merge(products_df, on='product_id', how='left')

    print("Merged DataFrame:")
    print(merged_df, "\n")

    merged_df['total_revenue'] = merged_df['quantity'] * merged_df['price']

    print("total_revenue stats:")
    print("Mean :", np.mean(merged_df['total_revenue']))
    print("Max  :", np.max(merged_df['total_revenue']))
    print("Min  :", np.min(merged_df['total_revenue']))

    city_revenue = merged_df.groupby('city')['total_revenue'].sum().reset_index()
    city_revenue = city_revenue.sort_values('total_revenue', ascending=False)

    print("\nTotal revenue per city:")
    print(city_revenue)

    return merged_df, city_revenue


# Task 4 - loading data into sqlite and running queries
def task4_data_loading(merged_df):
    print("\n--- Task 4: Data Loading (SQL) ---\n")

    conn = sqlite3.connect('retailmart.db')
    merged_df.to_sql('retail_sales', conn, if_exists='replace', index=False)
    print("Data loaded into SQLite table 'retail_sales'.")

    query = """
        SELECT product_name, SUM(quantity) as total_quantity_sold
        FROM retail_sales
        GROUP BY product_name
        ORDER BY total_quantity_sold DESC
        LIMIT 3
    """
    top3 = pd.read_sql_query(query, conn)
    print("\nTop 3 best-selling products by quantity:")
    print(top3)

    conn.close()


# Task 5 - reporting and insights
def task5_reporting(merged_df):
    print("\n--- Task 5: Reporting & Insights ---\n")

    conn = sqlite3.connect('retailmart.db')

    query = """
        SELECT store_name, sale_date, SUM(total_revenue) as daily_revenue
        FROM retail_sales
        GROUP BY store_name, sale_date
        ORDER BY store_name, sale_date
    """
    store_daily = pd.read_sql_query(query, conn)
    print("Total revenue per store per day:")
    print(store_daily)

    total_transactions = len(merged_df)
    total_revenue = merged_df['total_revenue'].sum()
    top_city = merged_df.groupby('city')['total_revenue'].sum().idxmax()
    top_product = merged_df.groupby('product_name')['quantity'].sum().idxmax()

    print("\nSummary Report")
    print("-" * 35)
    print(f"Total Transactions : {total_transactions}")
    print(f"Total Revenue      : Rs. {total_revenue:,.2f}")
    print(f"Top Selling City   : {top_city}")
    print(f"Top Selling Product: {top_product}")
    print("-" * 35)

    conn.close()


# Task 6 - main pipeline function with error handling
def run_pipeline():
    try:
        create_sample_data()

        sales_df, products_df, stores_df = task1_data_ingestion()

        sales_df = task2_data_cleaning(sales_df)

        merged_df, city_revenue = task3_data_transformation(sales_df, products_df, stores_df)

        task4_data_loading(merged_df)

        task5_reporting(merged_df)

        

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        print("Please make sure all CSV files are present in the current directory.")

    except pd.errors.EmptyDataError as e:
        print(f"Error: One of the CSV files is empty - {e}")

    except Exception as e:
        print(f"Something went wrong - {e}")


if __name__ == "__main__":
    run_pipeline()