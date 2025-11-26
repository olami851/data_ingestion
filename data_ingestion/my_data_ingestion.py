"""
Data Ingestion Module for Maji Ndogo Farm Survey Dataset
========================================================

This module sets up the foundational connections and configurations required to 
ingest and integrate multiple datasets from the Maji Ndogo farm survey project.

Key Components:
---------------
- Establishes a SQLite database connection to `Maji_Ndogo_farm_survey_small.db`
- Defines a comprehensive SQL query that performs a multi-table LEFT JOIN across 
  four core survey tables using `Field_ID` as the primary key:
    - geographic_features
    - weather_features
    - soil_and_crop_features
    - farm_management_features
- Configures module-specific logging under the name 'data_ingestion' with 
  timestamped INFO-level output
- Provides URLs for downloading supplementary weather and field-weather mapping 
  data from the Explore-AI public dataset repository

Purpose:
--------
This module serves as the entry point for loading and combining all farm survey 
data into a unified analytical base table, enabling downstream exploratory data 
analysis, visualization, and modeling of agricultural patterns in the Maji Ndogo 
region.

Dependencies:
-------------
- SQLAlchemy (for database connectivity)
- pandas (for data manipulation)
- logging (built-in)
- Standard Python libraries

Example Usage:
--------------
    >>> from sqlalchemy import create_engine
    >>> engine = create_engine(db_path)
    >>> with engine.connect() as connection:
    ...     df = pd.read_sql(text(sql_query), connection)

Note:
-----
The database file `Maji_Ndogo_farm_survey_small.db` must be present in the working 
directory or an absolute path should be provided.
"""

from sqlalchemy import create_engine, text
import logging
import pandas as pd
# Name our logger so we know that logs from this module come from the data_ingestion module
logger = logging.getLogger('data_ingestion')
# Set a basic logging message up that prints out a timestamp, the name of our logger, and the message
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
db_path = 'sqlite:///Maji_Ndogo_farm_survey_small.db'

sql_query = """
SELECT *
FROM geographic_features
LEFT JOIN weather_features USING (Field_ID)
LEFT JOIN soil_and_crop_features USING (Field_ID)
LEFT JOIN farm_management_features USING (Field_ID)
"""

weather_data_URL = "https://raw.githubusercontent.com/Explore-AI/Public-Data/master/Maji_Ndogo/Weather_station_data.csv"
weather_mapping_data_URL = "https://raw.githubusercontent.com/Explore-AI/Public-Data/master/Maji_Ndogo/Weather_data_field_mapping.csv"


### START FUNCTION
def create_db_engine(db_path):
    
    """
    Create and return a SQLAlchemy database engine from the given connection string.

    The function attempts to establish a connection to verify that the engine is valid.
    On success, it logs a success message and returns the engine.
    
    Args:
        db_path (str): SQLAlchemy database URL/connection string (e.g., 'sqlite:///example.db').

    Returns:
        sqlalchemy.engine.Engine: The created database engine.

    Raises:
        ImportError: If SQLAlchemy is not installed.
        Exception: If the engine cannot be created or the connection fails.
    """
    
    try:
        engine = create_engine(db_path)
        # Test connection
        with engine.connect() as conn:
            pass
        # test if the database engine was created successfully
        logger.info("Database engine created successfully.")
        return engine # Return the engine object if it all works well
    except ImportError: #If we get an ImportError, inform the user SQLAlchemy is not installed
        logger.error("SQLAlchemy is required to use this function. Please install it first.")
        raise e
    except Exception as e:# If we fail to create an engine inform the user
        logger.error(f"Failed to create database engine. Error: {e}")
        raise e
    
def query_data(engine, sql_query):

    """
    Execute a SQL query using the provided database engine and return the results as a pandas DataFrame.

    The function runs the query, checks that the result is not empty, and logs appropriate messages.
    If the query returns no rows, a ValueError is raised.

    Args:
        engine (sqlalchemy.engine.Engine): The SQLAlchemy engine connected to the database.
        sql_query (str): The SQL query string to execute.

    Returns:
        pd.DataFrame: DataFrame containing the query results.

    Raises:
        ValueError: If the query executes successfully but returns an empty result set.
        Exception: If the SQL query fails or any other error occurs during execution.
    """
    
    try:
        with engine.connect() as connection:
            df = pd.read_sql_query(text(sql_query), connection)
        if df.empty:
            # Log a message or handle the empty DataFrame scenario as needed
            msg = "The query returned an empty DataFrame."
            logger.error(msg)
            raise ValueError(msg)
        logger.info("Query executed successfully.")
        return df
    except ValueError as e: 
        logger.error(f"SQL query failed. Error: {e}")
        raise e
    except Exception as e:
        logger.error(f"An error occurred while querying the database. Error: {e}")
        raise e
    
def read_from_web_CSV(URL):

    """
    Read a CSV file directly from a web URL and return it as a pandas DataFrame.

    Args:
        URL (str): The complete web address (URL) of the CSV file.

    Returns:
        pd.DataFrame: DataFrame containing the data from the remote CSV.

    Raises:
        pd.errors.EmptyDataError: If the URL points to an empty or invalid CSV file.
        Exception: If any other error occurs while downloading or parsing the CSV 
                   (e.g., network issues, authentication problems, malformed data).
    """
    
    try:
        df = pd.read_csv(URL)
        logger.info("CSV file read successfully from the web.")
        return df
    except pd.errors.EmptyDataError as e:
        logger.error("The URL does not point to a valid CSV file. Please check the URL and try again.")
        raise e
    except Exception as e:
        logger.error(f"Failed to read CSV from the web. Error: {e}")
        raise e
    
### END FUNCTION