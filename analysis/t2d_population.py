from ehrql import create_dataset, codelist_from_csv
from ehrql.tables.tpp import (
    patients,
    practice_registrations,
    clinical_events,
)

# Create dataset
dataset = create_dataset()

# index date
index_date = "2020-03-31"

# Identify patients registered with a GP
has_registration = practice_registrations.for_patient_on(
    index_date
).exists_for_patient()

# Load T2D diagnosis codelist
t2d_codes = codelist_from_csv(
    "codelists/user-dnash1-diabetes-type-2-codes-used-in-national-audit-clone.csv",
    column="code",
)

# Find recorded T2D diagnoses on or before the index date
t2d_events = clinical_events.where(
    clinical_events.date.is_on_or_before(index_date)
).where(
    clinical_events.snomedct_code.is_in(t2d_codes)
)

# Identify patients with a recorded T2D diagnosis
has_t2d = t2d_events.exists_for_patient()

# Define population
dataset.define_population(has_registration)

# Extract patient characteristics
dataset.sex = patients.sex
dataset.age = patients.age_on(index_date)

# Identify recorded T2D diagnosis
dataset.has_t2d = has_t2d

# Configure dummy data generation
dataset.configure_dummy_data(population_size=100)
