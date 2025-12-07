import json

# Load the JSON data
with open('data/SD_Diagram.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Print statistics
print(f'Categories: {len(data)}')
total = 0
for cat in data:
    count = len(cat['symptoms'])
    print(f'{cat["category_name"]}: {count} symptoms')
    total += count

print(f'Total symptoms: {total}')