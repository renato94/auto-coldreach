from contextlib import contextmanager
import signal
from tqdm import tqdm
import multiprocessing
from db import get_db_cursor
from validate_email_address import validate_email
import dns


class TimeoutException(Exception):
    pass


@contextmanager
def time_limit(seconds):
    def signal_handler(signum, frame):
        raise TimeoutException("Timed out!")
    signal.signal(signal.SIGALRM, signal_handler)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)


def is_google(email):

    domain = email.split('@')[-1].lower()
    if domain == 'gmail.com':
        return True
    try:
        # Get MX records for the domain
        mx_records = dns.resolver.resolve(domain, 'MX')

        # Check if any MX record belongs to Google
        for mx in mx_records:
            if 'google.com' in str(mx.exchange):
                return True
    except Exception as e:
        print(f"Error checking MX records: {e}")
    return False


def verify_email_batch(batch):
    """Verifies a batch of emails."""
    cursor, conn = get_db_cursor()
    for id, email in batch:
        email = email.replace('}', '').replace('{', '')
        try:

            with time_limit(5):
                result = is_google(email)
        except Exception as e:
            result = None
        if result is None:
            result = False
        cursor.execute(
            "UPDATE companies SET email_verified = %s WHERE id = %s", (result, id))
        conn.commit()
    conn.close()


def chunkify(lst, n):
    """Splits a list into n roughly equal chunks."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]


def get_email_batch(batch_size, offset):
    """Fetch a batch of emails with a given offset."""
    cursor, conn = get_db_cursor()
    cursor.execute(
        """SELECT id, contact_email
        FROM companies 
        WHERE contact_email IS NOT NULL 
        AND email_verified IS True LIMIT %s OFFSET %s""",
        (batch_size, offset),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def main():
    """Main function to process email verification."""
    batch_size = 10000  # Size of each batch
    num_workers = 6  # Number of parallel processes
    cursor, conn = get_db_cursor()

    # Get the total number of emails to process
    cursor.execute(
        """SELECT COUNT(*) FROM companies 
        WHERE contact_email IS NOT NULL
        AND email_verified IS True 
        """
    )
    total_emails = cursor.fetchone()[0]
    conn.close()

    offset = 0

    with tqdm(total=total_emails, desc="Verifying Emails") as progress_bar:
        while True:
            email_batch = get_email_batch(batch_size, offset)
            if not email_batch:
                break  # Exit loop when no more records are available

            # Process email batches in parallel
            with multiprocessing.Pool(num_workers) as pool:
                pool.map(verify_email_batch, chunkify(
                    email_batch, num_workers))

            # Update the progress bar
            progress_bar.update(len(email_batch))
            offset += batch_size


if __name__ == "__main__":
    main()
