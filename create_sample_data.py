# create_sample_data.py
# Generates sample data based on examples from ETSI TR 104 180.

import pandas as pd

print("Generating sample data for ETSI Data Quality Metrics...\n")

# ============================================
# 1. Completeness Example (ETSI 5.1.3)
# ============================================
print("1. Completeness - Generating pump performance data...")

# Pump operation data (with some missing values)
pump_data = [
    [1, "2024-06-25 10:00:00", "P001", 45.2, 1.5, 500],
    [2, "2024-06-25 10:05:00", "P001", 45.8, 1.7, 505],
    [3, "2024-06-25 10:10:00", "P001", 46.1, None, 510],  # Missing Vibration
    [4, "2024-06-25 10:15:00", "P001", None, 1.6, 508],   # Missing Temperature
    [5, "2024-06-25 10:20:00", "P001", 47.0, 1.8, None],  # Missing Pressure
]

df_pump = pd.DataFrame(pump_data,
                       columns=['Index', 'Timestamp', 'PumpID',
                                'Temperature_C', 'Vibration_mm_s', 'Pressure_kPa'])
df_pump.to_csv('pump_data.csv', index=False)
print("    ✓ Created pump_data.csv (5 rows, 3 missing values)")

# ============================================
# 2. Accuracy Example (ETSI 5.4.3)
# ============================================
print("\n2. Accuracy - Generating product weight data...")

# Product weight accuracy data
product_data = [
    ["P-1001", "Laptop ABC", 1.5, 1.5, True],
    ["P-1002", "Mouse XYZ", 2.3, 2.1, False],      # Weight difference
    ["P-1003", "Keyboard Pro", 0.5, 0.5, True],
    ["P-1004", "Monitor Ultra", 8.7, 8.7, True],
    ["P-1005", "Tablet Max", 1.2, 1.0, False],     # Weight difference
    ["P-1006", "Speaker Set", 15.0, 15.5, False],  # Weight difference
    ["P-1007", "Webcam HD", 3.4, 3.4, True],
    ["P-1008", "Headset Pro", 0.8, 0.8, True],
    ["P-1009", "Router Fast", 5.5, 5.0, False],    # Weight difference
    ["P-1010", "Charger Quick", 2.0, 2.0, True]
]

df_products = pd.DataFrame(product_data,
                           columns=['ProductID', 'ProductName', 'ListedWeight_kg',
                                    'TrueWeight_kg', 'IsAccurate'])
df_products.to_csv('products.csv', index=False)
print("    ✓ Created products.csv (10 rows, 4 inaccurate values)")

# ============================================
# 3. Consistency Example (ETSI 5.6.3)
# ============================================
print("\n3. Consistency - Generating product category data...")

# Product category data (with format inconsistencies)
category_data = [
    ["P-001", "Laptop ABC", "Electronics", 999.00, 899.00, 50],
    ["P-002", "Mouse XYZ", "Electronics", 25.00, 30.00, 100],      # Price > DiscountPrice
    ["P-003", "Keyboard Pro", "Electronics", 75.00, 65.00, 75],
    ["P-004", "Monitor Ultra", "ELECTRONICS", 300.00, 280.00, 25], # Uppercase error
    ["P-005", "Desk Chair", "Furniture", 250.00, 225.00, 30],
    ["P-006", "Office Desk", "furniture", 450.00, 400.00, 15],     # Lowercase error
    ["P-007", "T-Shirt", "Clothing", 29.99, 24.99, 200],
    ["P-008", "Jeans", "Apparel", 79.99, 69.99, 150],              # Incorrect category
    ["P-009", "Sneakers", "Clothing", 89.99, 79.99, 100],
    ["P-010", "Backpack", "Accessories", 59.99, 49.99, 80]         # Incorrect category
]

df_categories = pd.DataFrame(category_data,
                             columns=['ProductID', 'ProductName', 'Category',
                                      'Price', 'DiscountPrice', 'StockQuantity'])
df_categories.to_csv('product_categories.csv', index=False)
print("    ✓ Created product_categories.csv (10 rows, 4 inconsistent values)")

# ============================================
# 4. Comprehensive Test Data (All issues)
# ============================================
print("\n4. Comprehensive - Generating customer data (with all issues)...")

customer_data = [
    [1, "John Doe", 35, "john@example.com", "2023-05-15", "Active"],
    [2, "Jane Smith", None, "jane@example.com", "2023-06-20", "Active"],      # Missing Age
    [3, "Bob Johnson", 28, "bob@invalid", "2023-07-10", "Active"],           # Email format error
    [4, "Alice Lee", 45, "alice@example.com", "Inactive"],
    [5, "John Doe", 35, "john@example.com", "2023-05-15", "Active"],          # Duplicate row
    [6, "Eve Adams", 150, "eve@example.com", "2023-09-12", "Active"],         # Age out of range
    [7, "Mike Brown", 22, "mike@example.com", "2023-10-01", "Pending"],
    [8, "Sara White", None, None, "2023-11-18", "Active"],                    # Multiple missing values
    [9, "Tom Green", 31, "tom@example.com", "2023-12-22", "active"],          # Status inconsistency
    [10, "Lily Black", 40, "lily@invalidcom", "invalid-date", "Unknown"]      # Multiple errors
]

df_customers = pd.DataFrame(customer_data,
                            columns=['CustomerID', 'Name', 'Age', 'Email',
                                     'PurchaseDate', 'Status'])
df_customers.to_csv('customers.csv', index=False)
print("    ✓ Created customers.csv (10 rows, various quality issues)")

print("\n" + "="*60)
print("All datasets created successfully!")
print("="*60)
print("\nGenerated files:")
print("  1. pump_data.csv          - For Completeness test")
print("  2. products.csv           - For Accuracy test")
print("  3. product_categories.csv - For Consistency test")
print("  4. customers.csv          - For Comprehensive test")
print("\nRun the test with the following command:")
print("  python data_quality_assessment.py")