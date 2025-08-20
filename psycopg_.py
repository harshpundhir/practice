import psycopg

with psycopg.connect("dbname=pagila user=postgres password=harsh port=5433") as conn:

    # Open a cursor to perform database operations
    with conn.cursor() as cur:

        # Execute a command: this creates a new table

        # Query the database and obtain data as Python objects.
        cur.execute("SELECT * FROM actor LIMIT 5")
        cur.fetchone()
        # will return (1, 100, "abc'def")

        # You can use `cur.fetchmany()`, `cur.fetchall()` to return a list
        # of several records, or even iterate on the cursor
        for record in cur:
            print(record)

        # Make the changes to the database persistent
        conn.commit()

        # Close communication with the database
        cur.close()