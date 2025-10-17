# data_quality_assessment.py
import pandas as pd
import great_expectations as gx
from great_expectations.core.batch import RuntimeBatchRequest
import warnings

# Suppress version-related warning messages from Great Expectations.
warnings.filterwarnings("ignore", category=UserWarning)

def etsi_completeness(validator, df, required_columns):
    """
    ETSI 5.1 Completeness - Accurate implementation of Dataset Completeness
    Formula: C_D = (Non-null cells / Total cells) * 100
    """
    print("\n" + "="*60)
    print("=== Completeness ===")
    print("="*60)
    
    # 1. Validate each column with GX
    print("\n[GX Validation]")
    gx_results = []
    for column in required_columns:
        result = validator.expect_column_values_to_not_be_null(column=column)
        gx_results.append(result)
        status = '✓ Pass' if result.success else '✗ Fail'
        print(f"  {column:20s}: {status}")
    
    # 2. Recalculate precisely using the ETSI formula
    N = len(df)  # Total number of rows
    M_req = len(required_columns)  # Number of required columns
    total_cells = N * M_req
    
    non_null_cells = df[required_columns].notna().sum().sum()
    missing_cells = total_cells - non_null_cells
    
    # Handle ZeroDivisionError if total_cells is 0
    etsi_score = (non_null_cells / total_cells) * 100 if total_cells > 0 else 0.0
    
    print(f"\n[ETSI Calculation]")
    print(f"  Total cells: {total_cells} ({N} rows × {M_req} cols)")
    print(f"  Non-null cells: {non_null_cells}")
    print(f"  Missing cells: {missing_cells}")
    print(f"  Completeness Score: {etsi_score:.2f}%")
    print(f"  Formula: C_D = (Non-null / Total) * 100")
    
    return {
        "etsi_completeness": round(etsi_score, 2),
        "total_cells": total_cells,
        "non_null_cells": non_null_cells,
        "missing_cells": missing_cells,
        "formula": "C_D = (Non-null / Total) * 100",
        "gx_validation": all(r.success for r in gx_results)
    }


def etsi_accuracy(validator, df, column, min_value=None, max_value=None, regex=None):
    """
    ETSI 5.4 Accuracy - Accurate implementation
    Formula: Accuracy Rate = (Correct values / Total values) * 100
    """
    print("\n" + "="*60)
    print(f"=== Accuracy: {column} ===")
    print("="*60)
    
    # 1. Validate with GX
    if min_value is not None and max_value is not None:
        result = validator.expect_column_values_to_be_between(
            column=column, min_value=min_value, max_value=max_value
        )
        print(f"\n[GX Validation (Range check: {min_value} ~ {max_value})]")
    elif regex:
        result = validator.expect_column_values_to_match_regex(
            column=column, regex=regex
        )
        print(f"\n[GX Validation (Format check)]")
    else:
        return {"error": "min/max or regex is required"}
    
    status = 'Pass' if result.success else 'Fail'
    print(f"  Result: {status}")
    
    # 2. Recalculate precisely using the ETSI formula
    total_values = len(df[column])  # Total including nulls
    
    if min_value is not None and max_value is not None:
        valid_mask = df[column].between(min_value, max_value, inclusive='both')
        correct_values = valid_mask.sum()
    else:
        valid_mask = df[column].astype(str).str.match(regex, na=False)
        correct_values = valid_mask.sum()
    
    incorrect_values = total_values - correct_values
    etsi_score = (correct_values / total_values) * 100 if total_values > 0 else 0.0
    
    print(f"\n[ETSI Calculation]")
    print(f"  Total values: {total_values}")
    print(f"  Correct values: {correct_values}")
    print(f"  Incorrect values: {incorrect_values}")
    print(f"  Accuracy Score: {etsi_score:.2f}%")
    print(f"  Formula: Accuracy = (Correct / Total) * 100")
    
    return {
        "etsi_accuracy": round(etsi_score, 2),
        "total_values": total_values,
        "correct_values": correct_values,
        "incorrect_values": incorrect_values,
        "formula": "Accuracy = (Correct / Total) * 100",
        "gx_validation": result.success
    }

def etsi_accuracy_weight_comparison(validator, df, listed_col, true_col, tolerance=0.0):
    """
    ETSI 5.4 Accuracy - Weight comparison (Matches the document example)
    Formula: Accuracy Rate = (Correct values / Total values) * 100
    """
    print("\n" + "="*60)
    print(f"=== Accuracy: {listed_col} vs {true_col} ===")
    print("="*60)
    
    # Calculate using ETSI formula
    total_values = len(df)
    
    # Check if ListedWeight == TrueWeight (within tolerance)
    weight_diff = abs(df[listed_col] - df[true_col])
    correct_mask = weight_diff <= tolerance
    correct_values = correct_mask.sum()
    incorrect_values = total_values - correct_values
    
    etsi_score = (correct_values / total_values) * 100 if total_values > 0 else 0.0
    
    print(f"\n[ETSI Calculation]")
    print(f"  Total products: {total_values}")
    print(f"  Correct weights: {correct_values}")
    print(f"  Incorrect weights: {incorrect_values}")
    print(f"  Tolerance: ±{tolerance} kg")
    print(f"  Accuracy Score: {etsi_score:.2f}%")
    print(f"  Formula: Accuracy = (Correct / Total) * 100")
    
    # Print details of incorrect products
    if incorrect_values > 0:
        print(f"\n  [Details of Incorrect Products]")
        incorrect_df = df[~correct_mask]
        for idx, row in incorrect_df.iterrows():
            diff = abs(row[listed_col] - row[true_col])
            print(f"    {row['ProductID']}: Listed={row[listed_col]}kg, "
                  f"True={row[true_col]}kg, Diff={diff:.2f}kg")
    
    return {
        "etsi_accuracy": round(etsi_score, 2),
        "total_values": total_values,
        "correct_values": correct_values,
        "incorrect_values": incorrect_values,
        "tolerance": tolerance,
        "formula": "Accuracy = (Correct / Total) * 100"
    }


def etsi_consistency(validator, df, column, allowed_values):
    """
    ETSI 5.6 Consistency - Accurate implementation
    Formula: Consistency Score = (Consistent values / Total values) * 100
    """
    print("\n" + "="*60)
    print(f"=== Consistency: {column} ===")
    print("="*60)
    
    # 1. Validate with GX
    result = validator.expect_column_values_to_be_in_set(
        column=column, value_set=allowed_values
    )
    
    status = '✓ Pass' if result.success else '✗ Fail'
    print(f"\n[GX Validation]")
    print(f"  Result: {status}")
    print(f"  Allowed values: {allowed_values}")
    
    # 2. Recalculate precisely using the ETSI formula
    total_values = len(df[column])  # Total including nulls
    
    consistent_mask = df[column].isin(allowed_values)
    consistent_values = consistent_mask.sum()
    inconsistent_values = total_values - consistent_values
    
    etsi_score = (consistent_values / total_values) * 100 if total_values > 0 else 0.0
    
    print(f"\n[ETSI Calculation]")
    print(f"  Total values: {total_values}")
    print(f"  Consistent values: {consistent_values}")
    print(f"  Inconsistent values: {inconsistent_values}")
    print(f"  Consistency Score: {etsi_score:.2f}%")
    print(f"  Formula: Consistency = (Consistent / Total) * 100")
    
    return {
        "etsi_consistency": round(etsi_score, 2),
        "total_values": total_values,
        "consistent_values": consistent_values,
        "inconsistent_values": inconsistent_values,
        "allowed_values": allowed_values,
        "formula": "Consistency = (Consistent / Total) * 100",
        "gx_validation": result.success
    }


def run_etsi_validation(csv_file, dataset_name, config):
    """
    Run ETSI data quality metrics (Improved version)
    """
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"\nError: Could not find the file '{csv_file}'. Skipping this test.")
        return None

    print("\n" + "#"*60)
    print(f"# ETSI Data Quality Assessment: {dataset_name}")
    print("#"*60)
    print(f"Dataset: {csv_file}")
    print(f"Size: {len(df)} rows × {len(df.columns)} columns")
    
    context = gx.get_context(project_root_dir='./gx') # Specify GX project directory
    
    datasource_name = "etsi_datasource"
    try:
        context.get_datasource(datasource_name)
    except ValueError:
        context.add_datasource(
            name=datasource_name,
            class_name="Datasource",
            execution_engine={"class_name": "PandasExecutionEngine"},
            data_connectors={
                "default_runtime_data_connector": {
                    "class_name": "RuntimeDataConnector",
                    "batch_identifiers": ["default_identifier"]
                }
            }
        )
    
    batch_request = RuntimeBatchRequest(
        datasource_name=datasource_name,
        data_connector_name="default_runtime_data_connector",
        data_asset_name=dataset_name,
        runtime_parameters={"batch_data": df},
        batch_identifiers={"default_identifier": dataset_name}
    )
    
    suite_name = f"{dataset_name}_suite"
    try:
        context.get_expectation_suite(suite_name)
    except gx.exceptions.DataContextError:
        context.add_expectation_suite(suite_name)
    
    validator = context.get_validator(
        batch_request=batch_request,
        expectation_suite_name=suite_name
    )
    
    results = {}
    
    # 1. Completeness
    if 'required_columns' in config:
        results['completeness'] = etsi_completeness(
            validator, df, config['required_columns']
        )
    
    # 2. Accuracy (multiple types)
    results['accuracy'] = {}
    if 'accuracy_checks' in config:
        for column, checks in config['accuracy_checks'].items():
            results['accuracy'][column] = etsi_accuracy(
                validator, df, column,
                min_value=checks.get('min'),
                max_value=checks.get('max'),
                regex=checks.get('regex')
            )

    if 'accuracy_weight_comparison_check' in config:
        check_params = config['accuracy_weight_comparison_check']
        results['accuracy']['weight_comparison'] = etsi_accuracy_weight_comparison(
            validator, df,
            listed_col=check_params['listed_col'],
            true_col=check_params['true_col'],
            tolerance=check_params.get('tolerance', 0.0)
        )
    
    # 3. Consistency
    if 'consistency_checks' in config:
        results['consistency'] = {}
        for column, allowed_values in config['consistency_checks'].items():
            results['consistency'][column] = etsi_consistency(
                validator, df, column, allowed_values
            )
            
    # Final Summary
    print("\n" + "="*60)
    print("Final ETSI Scores")
    print("="*60)
    
    if 'completeness' in results:
        print(f"Completeness: {results['completeness']['etsi_completeness']}%")
    
    if 'accuracy' in results and results['accuracy']:
        for check_name, result in results['accuracy'].items():
            print(f"Accuracy ({check_name}): {result['etsi_accuracy']}%")

    if 'consistency' in results:
        for col, result in results['consistency'].items():
            print(f"Consistency ({col}): {result['etsi_consistency']}%")
    
    print("="*60)
    
    return results


# ==============================================================================
# Main Execution Block
# ==============================================================================
if __name__ == "__main__":
    
    # This part is not needed in a real environment.
    # It just creates dummy data files for testing.
    try:
        # Pump data (contains nulls)
        pump_data = {
            'Timestamp': ['2023-10-01 10:00', '2023-10-01 10:01', '2023-10-01 10:02', '2023-10-01 10:03'],
            'PumpID': ['P001', 'P001', 'P002', 'P002'],
            'Temperature_C': [75.5, 76.1, None, 89.2],
            'Vibration_mm_s': [0.5, 0.52, 0.48, None],
            'Pressure_kPa': [3012, 3025, 2988, 3001]
        }
        pd.DataFrame(pump_data).to_csv('pump_data.csv', index=False)

        # Product weight data
        products_data = {
            'ProductID': ['PROD-A', 'PROD-B', 'PROD-C', 'PROD-D'],
            'ListedWeight_kg': [5.0, 10.2, 15.0, 20.8],
            'TrueWeight_kg': [5.01, 10.5, 15.0, 20.82]
        }
        pd.DataFrame(products_data).to_csv('products.csv', index=False)

        # Product category data
        category_data = {
            'ProductID': ['E-01', 'F-01', 'C-01', 'X-01'],
            'ProductName': ['Laptop', 'Sofa', 'T-Shirt', 'Unknown'],
            'Category': ['Electronics', 'Furniture', 'Clothing', 'Miscellaneous'],
            'Price': [1200, 800, 25, 10],
            'DiscountPrice': [1100, 750, 25, 10],
            'StockQuantity': [50, 20, 200, 500]
        }
        pd.DataFrame(category_data).to_csv('product_categories.csv', index=False)
    except Exception as e:
        print(f"Error while creating test data: {e}")

    # 1. Completeness Test (Pump Data)
    print("\n" + "Running Test 1: Completeness (Pump Performance Data)")
    pump_config = {
        'required_columns': ['Timestamp', 'PumpID', 'Temperature_C', 
                             'Vibration_mm_s', 'Pressure_kPa']
    }
    pump_results = run_etsi_validation('pump_data.csv', 'pump_performance', pump_config)
    
    # 2. Accuracy Test (Product Weight Data)
    print("\n" + "Running Test 2: Accuracy (Product Weight Data)")
    products_config = {
        'accuracy_weight_comparison_check': {
            'listed_col': 'ListedWeight_kg',
            'true_col': 'TrueWeight_kg',
            'tolerance': 0.1 # Tolerance 0.1kg
        }
    }
    products_results = run_etsi_validation('products.csv', 'products', products_config)

    # 3. Consistency Test (Product Category Data)
    print("\n" + "Running Test 3: Consistency (Product Category Data)")
    category_config = {
        'required_columns': ['ProductID', 'ProductName', 'Category', 
                             'Price', 'DiscountPrice', 'StockQuantity'],
        'consistency_checks': {
            'Category': ['Electronics', 'Furniture', 'Clothing'] # Allowed category list
        }
    }
    category_results = run_etsi_validation('product_categories.csv', 'categories', category_config)
    
    print("\nAll tests completed!")