import pandas as pd

from modules.database_manager import (
    create_dataset_tables,
    save_user_dataset,
    list_user_datasets,
    load_user_dataset,
    delete_user_dataset,
)

USER_ID = 1
DATASET_NAME = "test_sales_data"


def main():
    # 1. Ensure tables exist
    create_dataset_tables()
    print("1. Tables ready")

    # 2. Sample dataset
    df = pd.DataFrame({
        "Order_ID": [101, 102, 103],
        "Product": ["Laptop", "Mouse", "Keyboard"],
        "Sales": [50000, 800, 1500],
    })

    # 3. Save dataset
    result = save_user_dataset(
        USER_ID, DATASET_NAME, df
    )
    print("2. Save result:", result)

    # 4. List datasets
    datasets = list_user_datasets(USER_ID)
    print("3. Dataset list:", datasets)

    # 5. Load dataset
    loaded_df = load_user_dataset(
        USER_ID, DATASET_NAME
    )
    print("4. Loaded dataset:")
    print(loaded_df)

    # 6. Verify data
    assert loaded_df.equals(df), "Data verification failed!"
    print("5. Data verification successful")

    # 7. Delete test dataset
    deleted = delete_user_dataset(
        USER_ID, DATASET_NAME
    )
    print("6. Test dataset deleted:", deleted)


if __name__ == "__main__":
    main()