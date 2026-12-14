from ehrql import create_dataset, codelist_from_csv, case, when
from ehrql.tables.tpp import (
    patients,
    practice_registrations,
    clinical_events,
)

# Create dataset
dataset = create_dataset()

# Use the same index date as the existing project
index_date = "2020-03-31"

# Identify patients registered with a GP
has_registration = practice_registrations.for_patient_on(
    index_date
).exists_for_patient()

# Load CHF phenotype codes
hf_codes = codelist_from_csv(
    "analysis/heart_failure_phenotypes.csv",
    column="code",
)

# Find matching clinical events before index date
hf_events = clinical_events.where(
    clinical_events.date.is_on_or_before(index_date)
).where(
    clinical_events.snomedct_code.is_in(hf_codes)
)

# Identify patients with recorded phenotype codes
has_hf_phenotype = hf_events.exists_for_patient()

# Identify individual CHF phenotypes

has_hfref = hf_events.where(
    clinical_events.snomedct_code == "703272007"
).exists_for_patient()

has_hfmref = hf_events.where(
    clinical_events.snomedct_code == "788950000"
).exists_for_patient()

has_hfpef = hf_events.where(
    clinical_events.snomedct_code == "446221000"
).exists_for_patient()

# Define population
dataset.define_population(has_registration)
# Extract patient characteristics
dataset.sex = patients.sex
dataset.age = patients.age_on(index_date)

# Identify recorded CHF phenotype
dataset.has_hf_phenotype = has_hf_phenotype
dataset.has_hfref = has_hfref
dataset.has_hfmref = has_hfmref
dataset.has_hfpef = has_hfpef

# Count how many distinct CHF phenotypes are recorded
phenotype_count = (
    has_hfref.as_int()
    + has_hfmref.as_int()
    + has_hfpef.as_int()
)

# Assign CHF phenotype
hf_phenotype = case(
    when(phenotype_count > 1).then("Conflicting"),
    when(has_hfref).then("HFrEF"),
    when(has_hfmref).then("HFmrEF"),
    when(has_hfpef).then("HFpEF"),
    otherwise="Unknown",
)

dataset.hf_phenotype = hf_phenotype

# Configure synthetic data generation
dataset.configure_dummy_data(population_size=100)