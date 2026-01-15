from .types import PostgresConfig

# For PostgreSQL async operations
import asyncpg

async def load_postgres(config: PostgresConfig) -> str:
    """
    Load data from PostgreSQL table and return as formatted text.
    
    Args:
        config: PostgreSQL configuration containing connection details and table name
        
    Returns:
        str: Formatted text content from the PostgreSQL table
        
    Raises:
        Exception: If database connection or query fails
    """
    try:
        # Create connection string
        connection_string = f"postgresql://{config.user}:{config.password}@{config.host}:{config.port}/{config.database}"
        
        # Connect to PostgreSQL
        conn = await asyncpg.connect(connection_string)
        
        try:
            # Execute query to fetch all data from the specified table
            query = f"SELECT * FROM {config.table}"
            rows = await conn.fetch(query)
            
            if not rows:
                return f"No data found in table '{config.table}'"
            
            # Get column names
            columns = list(rows[0].keys()) if rows else []
            
            # Format data as text
            text_lines = []
            
            # Add header with column names
            text_lines.append("Table: " + config.table)
            text_lines.append("Columns: " + ", ".join(columns))
            text_lines.append("-" * 80)
            
            # Add each row as formatted text
            for i, row in enumerate(rows, 1):
                text_lines.append(f"Row {i}:")
                for col in columns:
                    value = row[col]
                    # Handle different data types
                    if value is None:
                        value_str = "NULL"
                    elif isinstance(value, (dict, list)):
                        value_str = str(value)
                    else:
                        value_str = str(value)
                    text_lines.append(f"  {col}: {value_str}")
                text_lines.append("")  # Empty line between rows
            
            # Join all lines into a single text string
            formatted_text = "\n".join(text_lines)
            
            print(f"Successfully loaded {len(rows)} rows from table '{config.table}'")
            return formatted_text
            
        finally:
            # Always close the connection
            await conn.close()
            
    except Exception as e:
        error_msg = f"Failed to load data from PostgreSQL: {str(e)}"
        print(error_msg)
        raise Exception(error_msg)