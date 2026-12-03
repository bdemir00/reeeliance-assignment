from decimal import Decimal
import pandas as pd
import logging
from manifest import CONTACT_ATTRIBUTES, SALES_ORDER_ATTRIBUTES


def transform_customers(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    logging.info(f'Transforming {len(df)} customer records')

    df_cdm = df.copy()

    # Remove whitespaces
    df_cdm = df_cdm.apply(lambda x: x.str.strip())

    # Drop duplicates
    initial_count = len(df_cdm)
    df_cdm = df_cdm.drop_duplicates()
    dupe_count = initial_count - len(df_cdm)

    if dupe_count > 0:
        logging.warning(f'Removed {dupe_count} duplicate records')

    invalid_mask = ~df_cdm['email_addr'].str.contains(
        r'^[\w\.-]+@[\w\.-]+\.\w+$', na=False
    )

    # Find and store rows with invalid email address
    invalid_emails = df.loc[df_cdm[invalid_mask].index]

    if not invalid_emails.empty:
        logging.warning(f'{len(invalid_emails)} invalid email addresses found')

    # Set invalid email address to NaN
    df_cdm.loc[invalid_mask, 'email_addr'] = None

    # Convert email address to lower case
    df_cdm['email_addr'] = df_cdm['email_addr'].str.lower()

    # Split full name into first and last name
    df_cdm[['firstname', 'lastname']] = df_cdm['full_name'].str.rsplit(
        ' ', n=1, expand=True
    )

    # Rename columns
    df_cdm = df_cdm.rename(
        columns={
            'cust_id': 'contactid',
            'email_addr': 'emailaddress1',
            'signup_date': 'createdon',
            'user_status': 'statecode',
        }
    )

    # Convert to datetime
    df_cdm['createdon'] = pd.to_datetime(
        arg=df_cdm['createdon'], format='mixed', utc=True
    )

    # Map status
    status_map = {'active': 0, 'inactive': 1}
    df_cdm['statecode'] = df_cdm['statecode'].str.lower().map(status_map)

    # Select columns
    df_cdm = df_cdm[
        [
            'contactid',
            'firstname',
            'lastname',
            'emailaddress1',
            'createdon',
            'statecode',
        ]
    ]

    logging.info(f'Successfully transformed {len(df_cdm)} contact records')

    return df_cdm, invalid_emails


def transform_orders(
    df: pd.DataFrame, customer_ids: list[str]
) -> tuple[pd.DataFrame, pd.DataFrame]:

    logging.info(f'Transforming {len(df)} order records')

    df_cdm = df.copy()

    # Remove whitespaces
    df_cdm = df_cdm.apply(lambda x: x.str.strip())

    # Drop duplicates
    initial_count = len(df_cdm)
    df_cdm = df_cdm.drop_duplicates()
    dupe_count = initial_count - len(df_cdm)

    if dupe_count > 0:
        logging.warning(f'Removed {dupe_count} duplicate records')

    orphan_mask = ~df_cdm['customer_id'].isin(customer_ids)

    # Find and store orders without an existing customer
    orphan_orders = df.loc[df_cdm[orphan_mask].index]

    if not orphan_orders.empty:
        logging.warning(f'{len(orphan_orders)} orders without existing customer found')

    # Remove orders without an existing customer
    df_cdm = df_cdm[~orphan_mask]

    # Rename columns
    df_cdm = df_cdm.rename(
        columns={
            'tx_id': 'salesorderid',
            'customer_id': 'customerid',
            'amount_usd': 'totalamount',
            'tx_timestamp': 'createdon',
        }
    )

    df_cdm['totalamount'] = df_cdm['totalamount'].map(lambda x: Decimal(str(x)))

    # Convert to datetime
    df_cdm['createdon'] = pd.to_datetime(
        arg=df_cdm['createdon'], format='mixed', utc=True
    )

    # Select columns
    df_cdm = df_cdm[
        [
            'salesorderid',
            'customerid',
            'totalamount',
            'createdon',
        ]
    ]

    logging.info(f'Successfully transformed {len(df_cdm)} sales order records')

    return df_cdm, orphan_orders
