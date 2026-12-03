from pathlib import Path
import logging
from extract import extract_csv
from transform import transform_customers, transform_orders
from load import load_csv
from manifest import save_manifest

BASE_DIR = Path(__file__).parent.parent
RAW_DIR = BASE_DIR / 'data' / 'raw'
CDM_DIR = BASE_DIR / 'cdm_lakehouse'
LOG_DIR = BASE_DIR / 'logs'

LOG_FILE = LOG_DIR / 'pipeline.log'
MANIFEST_FILE = CDM_DIR / 'model.json'

CUSTOMER_FILE = RAW_DIR / 'raw_customers.csv'
ORDER_FILE = RAW_DIR / 'raw_orders.csv'

CONTACT_FILE = CDM_DIR / 'Contact' / 'Contact.csv'
SALES_ORDER_FILE = CDM_DIR / 'SalesOrder' / 'SalesOrder.csv'

INVALID_EMAILS_FILE = LOG_DIR / 'invalid_emails.csv'
ORPHAN_ORDERS_FILE = LOG_DIR / 'orphan_orders.csv'

CUSTOMER_FIELDS = ['cust_id', 'full_name', 'email_addr', 'signup_date', 'user_status']
ORDER_FIELDS = ['tx_id', 'customer_id', 'amount_usd', 'tx_timestamp']


def setup_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    console_handler = logging.StreamHandler()
    file_handler = logging.FileHandler(LOG_FILE, mode='w', encoding='utf-8')

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[console_handler, file_handler],
    )


def main():
    logging.info('Pipeline started')

    # Extract raw data
    customers_raw = extract_csv(CUSTOMER_FILE, CUSTOMER_FIELDS)
    orders_raw = extract_csv(ORDER_FILE, ORDER_FIELDS)

    # Transform raw data and identify faulty records
    contact_cdm, invalid_emails = transform_customers(customers_raw)

    contacts_ids = contact_cdm['contactid']
    sales_order_cdm, orphan_orders = transform_orders(orders_raw, contacts_ids)

    # Load transformed data
    load_csv(contact_cdm, CONTACT_FILE)
    load_csv(invalid_emails, INVALID_EMAILS_FILE)
    load_csv(sales_order_cdm, SALES_ORDER_FILE)
    load_csv(orphan_orders, ORPHAN_ORDERS_FILE)

    # Create model.json
    save_manifest(MANIFEST_FILE)

    logging.info('Pipeline finished')

if __name__ == '__main__':
    setup_logging()

    try:
        main()
    except Exception as e:
        logging.exception(f'Pipeline failed {e}')
        raise
