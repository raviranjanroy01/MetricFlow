import csv
import random
import copy
from datetime import datetime, timedelta

# Set seed for reproducibility
random.seed(42)

# --- Data pools (expanded for 2000 rows) ---
first_names = [
    'Sarah', 'Mike', 'Emma', 'David', 'Lisa', 'Tom', 'Anna', 'Robert', 'Maria', 'James',
    'Patricia', 'Christopher', 'Amanda', 'Daniel', 'Nancy', 'Mark', 'Susan', 'Paul', 'Karen',
    'Steven', 'Michelle', 'Richard', 'Dorothy', 'Jose', 'Thomas', 'William', 'Barbara',
    'Charles', 'Diane', 'Ronald', 'Betty', 'Jerry', 'Kevin', 'Kimberly', 'Cynthia', 'Frank',
    'Deborah', 'Helen', 'Larry', 'Donna', 'Carol', 'Ruth', 'Kenneth', 'Sandra', 'Joseph',
    'Margaret', 'Carolyn', 'Jeffrey', 'Ashley', 'Stephanie', 'Daniel', 'Emily', 'Ryan',
    'Katherine', 'Jonathan', 'Linda', 'Eric', 'Brenda', 'Scott', 'Angela', 'Gregory',
    'Brian', 'Pamela', 'Raymond', 'Judy', 'Anthony', 'Janet', 'Harold', 'Gloria',
    'Ralph', 'Martha', 'Jesse', 'Roger', 'Lillian', 'Keith', 'Joan', 'Patrick',
    'Mildred', 'Howard', 'Rebecca', 'Bobby', 'Shirley', 'Todd', 'Susan', 'Kevin',
    'Joyce', 'Lawrence', 'Marie', 'Peter', 'Phyllis', 'Adam', 'Albert', 'Denise',
    'Ruby', 'Benjamin', 'Paula', 'Gary', 'Carolyn', 'Angela', 'Roy', 'Catherine',
    'Victor', 'Diana', 'Randy', 'Lori', 'Earl', 'Sara', 'Jacqueline', 'Walter',
    'Judith', 'Bruce', 'Alice', 'Johnny', 'Juanita', 'Thelma', 'Carl', 'Doris',
    'Harry', 'Sharon', 'Billy', 'Rose', 'Jonathan', 'Deborah', 'David', 'Linda',
    'Kimberly', 'Stephen', 'Virginia', 'Danny', 'Andrea', 'Diane', 'Louis',
    'Sandra', 'Anthony', 'Michelle', 'Gregory', 'Carol', 'Jack', 'Jesse',
    'Kathleen', 'Richard', 'Brenda', 'George', 'Stephanie', 'Frank', 'Debra',
    'Craig', 'Annie', 'Jamie', 'Marilyn', 'Wayne', 'Cynthia', 'Nicholas',
    'Jordan', 'Tammy', 'Andrew', 'Katherine', 'Sean', 'Erin', 'Hannah', 'Alan',
    'Nathan', 'Meghan', 'Joshua', 'Douglas', 'Ashley', 'Matthew', 'Ryan',
    'Megan', 'Ethan', 'Olivia', 'Jacob', 'Sophia', 'Maya', 'Oliver', 'Emma',
    'Liam', 'Isabella', 'Noah', 'Abigail', 'Mia', 'Lucas', 'Ava', 'Henry',
    'Zoe', 'Jack', 'Penelope', 'Gabriella', 'Samuel', 'Ella', 'Benjamin',
    'Madison', 'Logan', 'Sofia', 'Aiden', 'Amelia', 'Mason', 'Harper',
    'Elijah', 'Avery', 'Layla', 'Charlotte', 'Evelyn', 'Owen', 'William',
    'Lucy', 'Eleanor', 'Chris', 'Kelly', 'Nina', 'Arthur', 'Julie', 'Carlos',
    'Jason', 'Samantha', 'Diego', 'Elena', 'Marcus', 'Naomi', 'Oscar', 'Quinn'
]

last_names = [
    'Chen', 'Rodriguez', 'Watson', 'Kim', 'Park', 'Wilson', 'Johnson', 'Lee',
    'Garcia', 'Brown', 'Martinez', 'Davis', 'White', 'Thompson', 'Moore',
    'Taylor', 'Anderson', 'Thomas', 'Jackson', 'Harris', 'Martin', 'Clark',
    'Walker', 'Wright', 'Lopez', 'Hill', 'Scott', 'Green', 'Adams', 'Baker',
    'Nelson', 'Carter', 'Mitchell', 'Perez', 'Roberts', 'Turner', 'Phillips',
    'Campbell', 'Parker', 'Evans', 'Edwards', 'Collins', 'Stewart', 'Morris',
    'Rivera', 'Cook', 'Morgan', 'Murphy', 'Bailey', 'Cooper', 'Richardson',
    'Cox', 'Howard', 'Ward', 'Perry', 'Reed', 'Ross', 'Bennett', 'Wood',
    'Barnes', 'Powell', 'Russell', 'Jenkins', 'Long', 'Patterson', 'Brooks',
    'Bryant', 'Sanchez', 'Diaz', 'Williams', 'Gray', 'Hughes', 'Young',
    'Flores', 'Bell', 'Porter', 'Sanders', 'Price', 'Miller', 'King',
    'Wright', 'Lopez', 'Hill', 'Scott', 'Green', 'Adams', 'Baker', 'Nelson',
    'Carter', 'Mitchell', 'Perez', 'Roberts', 'Turner', 'Phillips', 'Campbell',
    'Parker', 'Evans', 'Edwards', 'Collins', 'Stewart', 'Morris', 'Rivera',
    'Cruz', 'Reyes', 'Gutierrez', 'Mendoza', 'Fernandez', 'Moreno'
]

cities = [
    'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'San Antonio',
    'San Diego', 'Dallas', 'San Jose', 'Austin', 'Fort Worth', 'Charlotte',
    'Columbus', 'Indianapolis', 'Seattle', 'Denver', 'Washington', 'Boston',
    'El Paso', 'Nashville', 'Detroit', 'Memphis', 'Portland', 'Oklahoma City',
    'Las Vegas', 'Baltimore', 'Atlanta', 'Omaha', 'Raleigh', 'Miami',
    'Oakland', 'Minneapolis', 'Tulsa', 'Wichita', 'New Orleans', 'Arlington',
    'Colorado Springs', 'San Francisco', 'Cleveland', 'Metro City',
    'Kansas City', 'Virginia Beach', 'Long Beach', 'St. Louis', 'Louisville',
    'Orlando', 'Pittsburgh', 'Sacramento', 'Cincinnati', 'Milwaukee',
    'Jacksonville', 'Fort Worth', 'Austin', 'San Juan', 'Tampa', 'St. Petersburg'
]

countries = ['USA', 'USA', 'USA', 'USA', 'USA', 'Canada', 'UK', 'Australia']

statuses = ['pending', 'Pending', 'PENDING', 'done', 'Done', 'completed',
            'failed', 'Failed', 'active', 'inactive', '']

# --- Generator functions ---
def generate_phone():
    formats = [
        lambda: f"+91 {random.randint(9000000000, 9999999999)}",
        lambda: f"+1-{random.randint(100, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
        lambda: f"({random.randint(100, 999)}) {random.randint(100, 999)}-{random.randint(1000, 9999)}",
        lambda: f"{random.randint(100, 999)}.{random.randint(100, 999)}.{random.randint(1000, 9999)}",
        lambda: f"{random.randint(100, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
        lambda: f"{random.randint(1000000000, 9999999999)}",
        lambda: f"{random.randint(100, 999)} {random.randint(100, 999)} {random.randint(1000, 9999)}",
        lambda: f"+44 {random.randint(7000000000, 7999999999)}",
        lambda: f"+61 {random.randint(400000000, 499999999)}",
        lambda: f"0{random.randint(100, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}",
        lambda: ""  # missing
    ]
    return random.choice(formats)()

def generate_email(first, last):
    patterns = [
        f"{first.lower()}.{last.lower()}@email.com",
        f"{first.lower()}.{last.lower()}@{last.lower()}.com",
        f"{first.lower()}{random.randint(1, 99)}@email.com",
        f"{first[0].lower()}{last.lower()}@email.com",
        f"{first.lower()}{last[0].lower()}@company.org",
        f"{first.lower()}.{last.lower()}@gmail.com",
        f"{first.lower()}.{last.lower()}@yahoo.com",
        f"{first.lower()}.{last.lower()}@outlook.com",
        f"{first.lower()}@",  # malformed - missing domain
        f"{first.lower()}.{last.lower()}",  # missing domain
        f"{first.lower()}.{last.lower()}@",  # malformed
        f"{first.lower()}{last.lower()}@",  # malformed
        f"{first[0].lower()}{last.lower()}@",  # malformed
        "",  # missing
        f"{first.lower()}.{last.lower()}@.com",  # malformed
        f"{first.lower()}@{last.lower()}.",  # malformed
        f"invalid-email-{random.randint(1, 100)}"
    ]
    return random.choice(patterns)

def generate_amount():
    patterns = [
        lambda: round(random.uniform(50, 50000), 2),
        lambda: random.choice(['', 'N/A', '0', '0.00']),
        lambda: f"${round(random.uniform(50, 50000), 2)}",
        lambda: f"{round(random.uniform(50, 50000), 2)} USD",
        lambda: f"{round(random.uniform(50, 50000), 2)} EUR",
        lambda: str(random.randint(50, 50000)),
        lambda: f"{random.randint(50, 50000)}.00",
        lambda: 'invalid_amount',
        lambda: f"{round(random.uniform(50, 50000), 2)} ",  # trailing space
        lambda: f" {round(random.uniform(50, 50000), 2)}",  # leading space
        lambda: f"${random.randint(50, 50000)}",  # no decimals
        lambda: f"{random.randint(50, 50000)}.0"  # one decimal
    ]
    return random.choice(patterns)()

def generate_date():
    start = datetime(2023, 1, 1)
    end = datetime(2024, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    date = start + timedelta(days=random_days)
    
    patterns = [
        lambda: date.strftime('%Y-%m-%d'),
        lambda: date.strftime('%m/%d/%Y'),
        lambda: date.strftime('%d-%m-%Y'),
        lambda: date.strftime('%Y.%m.%d'),
        lambda: date.strftime('%b %d, %Y'),
        lambda: date.strftime('%d/%m/%Y'),
        lambda: date.strftime('%Y/%m/%d'),
        lambda: date.strftime('%m-%d-%Y'),
        lambda: date.strftime('%d.%m.%Y'),
        lambda: date.strftime('%B %d, %Y'),
        lambda: '',  # missing
        lambda: 'invalid-date',
        lambda: '2024-00-00',  # invalid
        lambda: '2024-13-01'  # invalid
    ]
    return random.choice(patterns)()

def generate_notes():
    notes_pool = [
        '', 'Urgent', 'Need follow-up', 'Payment pending', 'Awaiting approval',
        'Completed successfully', 'Refund requested', 'Chargeback', 'Invalid card',
        'Delivered', 'In progress', 'On hold', 'Priority', 'Low priority',
        'Missing documentation', 'Approved', 'Rejected', 'Escalated',
        'Contact customer', 'Waiting for response', 'Duplicate entry',
        'Check with accounting', 'Review required', 'Fraud alert',
        'Partial payment', 'Delayed shipment', 'Address correction needed',
        f"Note {random.randint(1, 500)}",
        f"Comment {random.choice(['A', 'B', 'C', 'D', 'E'])}",
        ' ' * random.randint(1, 5),  # spaces only
        '⚠️ Urgent - action required',
        '✅ Completed - no issues',
        '❌ Failed - payment error',
        '⏳ In progress - ETA 2 days',
        '🔴 Critical - immediate attention',
        '📌 Follow-up scheduled',
        f"Internal note #{random.randint(1000, 9999)}",
        'Needs manager approval',
        'Customer called - callback requested',
        'Invoice pending',
        'Waiting on vendor',
        'Quality check pending'
    ]
    return random.choice(notes_pool)

def generate_name():
    first = random.choice(first_names)
    last = random.choice(last_names)
    
    # Inconsistent capitalization (30% chance)
    if random.random() < 0.3:
        case = random.choice(['lower', 'upper', 'title', 'mixed'])
        if case == 'lower':
            first = first.lower()
            last = last.lower()
        elif case == 'upper':
            first = first.upper()
            last = last.upper()
        elif case == 'mixed':
            first = first.capitalize() if random.random() < 0.5 else first.lower()
            last = last.upper() if random.random() < 0.5 else last.lower()
        # title is default
    
    return f"{first} {last}"

def generate_city():
    city = random.choice(cities)
    # Inconsistent capitalization (30% chance)
    if random.random() < 0.3:
        case = random.choice(['lower', 'upper', 'mixed'])
        if case == 'lower':
            city = city.lower()
        elif case == 'upper':
            city = city.upper()
        else:
            city = city.capitalize() if random.random() < 0.5 else city.upper()
    return city

# --- Generate base rows ---
base_rows = []
row_count = 0

# Generate 1300 unique-ish rows
for _ in range(1300):
    name = generate_name()
    first, last = name.split()
    email = generate_email(first, last)
    phone = generate_phone()
    city = generate_city()
    country = random.choice(countries)
    amount = generate_amount()
    status = random.choice(statuses)
    created_at = generate_date()
    notes = generate_notes()
    
    row_count += 1
    row = [row_count, name, email, phone, city, country, amount, status, created_at, notes]
    base_rows.append(row)

# --- Generate duplicates (700 rows to reach 2000) ---
duplicates = []
for _ in range(700):
    original = random.choice(base_rows)
    dup_row = copy.copy(original)
    row_count += 1
    dup_row[0] = row_count
    
    # Add some variation to duplicates
    if random.random() < 0.4:
        # Change one field slightly
        mutation = random.choice(['name', 'email', 'phone', 'city', 'amount', 'status', 'notes'])
        if mutation == 'name':
            dup_row[1] = dup_row[1].swapcase()
        elif mutation == 'email':
            parts = dup_row[2].split('@')
            if len(parts) > 1 and parts[1]:
                dup_row[2] = parts[0] + '@' + parts[1].swapcase()
            else:
                dup_row[2] = dup_row[2] + '.com'
        elif mutation == 'phone':
            dup_row[3] = generate_phone()
        elif mutation == 'city':
            dup_row[4] = dup_row[4].swapcase()
        elif mutation == 'amount':
            if isinstance(dup_row[6], (int, float)):
                dup_row[6] = round(dup_row[6] * random.uniform(0.8, 1.2), 2)
        elif mutation == 'status':
            dup_row[7] = random.choice(statuses)
        elif mutation == 'notes':
            dup_row[9] = generate_notes()
    
    duplicates.append(dup_row)

# --- Generate additional random rows to hit exactly 2000 if needed ---
additional = []
while len(base_rows) + len(duplicates) + len(additional) < 2000:
    name = generate_name()
    first, last = name.split()
    row_count += 1
    additional.append([
        row_count,
        name,
        generate_email(first, last),
        generate_phone(),
        generate_city(),
        random.choice(countries),
        generate_amount(),
        random.choice(statuses),
        generate_date(),
        generate_notes()
    ])

# Combine all rows
all_rows = base_rows + duplicates + additional

# Shuffle to mix duplicates throughout
random.shuffle(all_rows)

# Reassign IDs sequentially
for i, row in enumerate(all_rows, 1):
    row[0] = i

# --- Write to CSV ---
filename = 'metricflow_messy_data_2000.csv'
with open(filename, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['id', 'name', 'email', 'phone', 'city', 'country', 'amount', 'status', 'created_at', 'notes'])
    writer.writerows(all_rows)

print(f"✅ Generated {len(all_rows)} rows in {filename}")
print(f"   - Base rows: {len(base_rows)}")
print(f"   - Duplicates: {len(duplicates)}")
print(f"   - Additional: {len(additional)}")

# --- Summary statistics ---
print("\n📊 Data Quality Issues Summary:")
print("=" * 50)

# Count issues
missing_email = sum(1 for row in all_rows if not row[2] or '@' not in row[2])
missing_phone = sum(1 for row in all_rows if not row[3])
missing_city = sum(1 for row in all_rows if not row[4])
missing_notes = sum(1 for row in all_rows if not row[9] or row[9].strip() == '')
inconsistent_status = sum(1 for row in all_rows if row[7] and row[7].lower() in ['pending', 'done', 'completed', 'failed', 'active'])
amount_with_symbols = sum(1 for row in all_rows if isinstance(row[6], str) and any(c in row[6] for c in ['$', '€', 'USD', 'EUR']))
amount_blank = sum(1 for row in all_rows if not row[6] or str(row[6]).strip() == '' or str(row[6]).lower() == 'n/a')
date_malformed = sum(1 for row in all_rows if row[8] and ('invalid' in str(row[8]).lower() or '00-00' in str(row[8]) or '13-' in str(row[8])))

print(f"Missing/Invalid emails: {missing_email} ({missing_email/len(all_rows)*100:.1f}%)")
print(f"Missing phones: {missing_phone} ({missing_phone/len(all_rows)*100:.1f}%)")
print(f"Missing cities: {missing_city} ({missing_city/len(all_rows)*100:.1f}%)")
print(f"Missing/blank notes: {missing_notes} ({missing_notes/len(all_rows)*100:.1f}%)")
print(f"Amounts with currency symbols: {amount_with_symbols} ({amount_with_symbols/len(all_rows)*100:.1f}%)")
print(f"Blank/N/A amounts: {amount_blank} ({amount_blank/len(all_rows)*100:.1f}%)")
print(f"Malformed dates: {date_malformed} ({date_malformed/len(all_rows)*100:.1f}%)")

# Count duplicate rows by name+email combination
name_email_pairs = {}
for row in all_rows:
    key = f"{row[1]}|{row[2]}"
    name_email_pairs[key] = name_email_pairs.get(key, 0) + 1
duplicate_pairs = sum(1 for count in name_email_pairs.values() if count > 1)
print(f"Duplicate name+email pairs detected: {duplicate_pairs}")

print(f"\nTotal rows: {len(all_rows)}")