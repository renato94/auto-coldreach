import pandas as pd
import psycopg2
import os
import numpy as np
from tqdm import tqdm

n_employees_range = {
    "1-10": "c_00001_00010",
    "11-50": "c_00011_00050",
    "51-100": "c_00051_00100",
    "101-250": "c_00101_00250",
    "251-500": "c_00251_00500",
    "501-1000": "c_00501_01000",
    "1001-5000": "c_01001_05000",
    "5001-10000": "c_05001_10000",
    "10000+": "c_10001_max"
}

reverse_n_employees_range = {v: k for k, v in n_employees_range.items()}


csv_to_db_mapping = {
    '2-10': '1-10',
    '11-50': '11-50',
    '51-200': '51-100',
    '201-500': '101-250',
    '501-1,000': '251-500',
    '1,001-5,000': '1001-5000',
    '5,001-10,000': '5001-10000',
    '10,001+': '10000+',
    '0-1': '1-10',  # Assuming '0-1' maps to '1-10'
}

def convert_followers_to_int(followers):
    if isinstance(followers, str):
        followers = followers.replace("followers", "").strip().lower()
        if followers.endswith("k"):
            return int(float(followers.replace("k", "")) * 1000)
        elif followers.endswith("m"):
            return int(float(followers.replace("m", "")) * 1000000)
        else:
            return 0


def convert_linkedin_row_to_dict(row):
    return {
        "name": row.Name,
        "description": row.Description,
        "website": row.website,
        "facebook": None,
        "twitter": None,
        "contact_email": None,
        "phone_number": None,
        "ipo_status": None,
        "employee_range": row["employee range"],
        "linkedin": row.url,
        "linkedin_logo": row.Logo,
        "linkedin_overview": row.overview,
        "linkedin_members": int(row.members) if not pd.isnull(row.members) else None,
        "founders": None,
        "linkedin_followers": convert_followers_to_int(row.followers),
        "locations": [row.Location] if isinstance(row.Location, str) else [],
        "categories": [f.strip() for f in row.Specialities.split(",")] if isinstance(row.Specialities, str) else [],
    }


def convert_row_to_dict(row):

    return {
        "name": row['name'],
        "description": row.short_description if not pd.isnull(row.short_description) else None,
        "contact_email": [row.contact_email] if not pd.isnull(row.contact_email) else None,
        "phone_number": row.phone_number if not pd.isnull(row.phone_number) else None,
        "website": row.website if not pd.isnull(row.website) else None,
        "linkedin": row.linkedin if not pd.isnull(row.linkedin) else None,
        "twitter": row.twitter if not pd.isnull(row.twitter) else None,
        "facebook": row.facebook if not pd.isnull(row.facebook) else None,
        "locations": [f.strip() for f in row.locations.split(",") if not pd.isnull(f)] if isinstance(row.locations, str) else None,
        "categories": [f.strip() for f in row.categories.split(",") if not pd.isnull(f) and isinstance(f, str)] if isinstance(row.categories, str) else None,
        "ipo_status": row.ipo_status if not pd.isnull(row.ipo_status) else None,
        "employee_range": reverse_n_employees_range[row.num_employees_enum.strip()]
    if not pd.isnull(row.num_employees_enum) and row.num_employees_enum.strip() in reverse_n_employees_range
    else None,
        "linkedin_logo": None,
        "linkedin_overview": None,
        "linkedin_members": None,
        "linkedin_followers": None,
        "founders": [f.strip() for f in row.founders.split(",") if not pd.isnull(f)] if isinstance(row.founders, str) else None
    }


def insert_row_to_db(row_dict, cursor, conn):
    """Inserts a single row dictionary into the companies table."""
    insert_query = """
        INSERT INTO companies (
            name, website, description, employee_range, contact_email, phone_number, 
            locations, founders, linkedin, facebook, twitter, categories, ipo_status,
            linkedin_logo, linkedin_overview, linkedin_members, linkedin_followers
        ) VALUES (
            %(name)s, %(website)s, %(description)s, %(employee_range)s, %(contact_email)s, %(phone_number)s, 
            %(locations)s, %(founders)s, %(linkedin)s, %(facebook)s, %(twitter)s, %(categories)s, %(ipo_status)s,
            %(linkedin_logo)s, %(linkedin_overview)s, %(linkedin_members)s, %(linkedin_followers)s
        )
    """

    # Execute the insert query with the data dictionary
    cursor.execute(insert_query, row_dict)
    conn.commit()  # Commit the transaction


def get_db_cursor():
    conn = psycopg2.connect(
        database="postgres",
        host=os.getenv("DATABASE_HOST", "localhost"),
        user=os.getenv("DATABASE_USER", "renato"),
        password=os.getenv("DATABASE_PASSWORD", "postgres"),
        port=os.getenv("DATABASE_PORT", "5432"),
    )
    return conn.cursor(), conn


def read_crunchbase_files():
    crunchbase_folder = "/Users/renato/Desktop/crunchbase"
    for f in os.listdir(crunchbase_folder):
        if f.endswith('.csv'):
            df = pd.read_csv(f"{crunchbase_folder}/{f}")
            rows = df.apply(convert_row_to_dict, axis=1).to_list()

            cursor, conn = get_db_cursor()
            for row in tqdm(rows):
                insert_row_to_db(row, cursor, conn)
            cursor.close()
            conn.close()


def read_linkedin_file():
    linkedin_file = "/Users/renato/Desktop/teambox.csv"
    df = pd.read_csv(linkedin_file)
    print(df.columns)
    
    print(df["employee range"].unique().tolist())
    df['employee range'] = df['employee range'].replace(csv_to_db_mapping).replace(csv_to_db_mapping).apply(lambda x: None if pd.isnull(x) else x)

    rows = df.apply(convert_linkedin_row_to_dict, axis=1).to_list()
    cursor, conn = get_db_cursor()
    for row in tqdm(rows):
        insert_row_to_db(row, cursor, conn)
    cursor.close()
    conn.close()



# read_linkedin_file()
# read_crunchbase_files()