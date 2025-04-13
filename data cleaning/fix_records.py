import csv

# Path to the original CSV file
input_filepath = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_products_dataset.csv'
# Path to the output CSV file with records missing specified values removed
output_filepath = '/Users/anuragchaturvedi/Downloads/smart-card/adv-db/archive/olist_products_dataset2.csv'

# Fields to check for missing values. Adjust this list based on your needs.
fields_to_check = ['product_id', 'product_category_name', 'product_name_length', 'product_description_length', 'product_photos_qty', 'product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm']

def remove_records_with_missing_values(input_filepath, output_filepath, fields_to_check):
    with open(input_filepath, 'r', encoding='utf-8') as input_file, open(output_filepath, 'w', encoding='utf-8', newline='') as output_file:
        reader = csv.DictReader(input_file)
        writer = csv.DictWriter(output_file, fieldnames=reader.fieldnames)
        writer.writeheader()
        # Iterate over each row in the input CSV
        for row in reader:
            # Check if any of the specified fields are missing or empty in the current row
            if all(row[field].strip() for field in fields_to_check):
                # If no fields are missing, write the row to the output file
                writer.writerow(row)

# Call the function with your file paths and fields to check
remove_records_with_missing_values(input_filepath, output_filepath, fields_to_check)

print(f"Filtered CSV saved to: {output_filepath}")
