from faker import Faker
import random
import datetime
import json
from pprint import pprint
fake = Faker()


enhanced_reporting_structures = {
    "Technology": {
        "CEO": {"employees": 1, "report": None},
        "CTO": {"employees": 1, "report": "CEO"},
        "CFO": {"employees": 1, "report": "CEO"},
        "COO": {"employees": 1, "report": "CEO"},
        "Senior Vice President": {"employees": 1, "report": "CEO"},
        "Vice President": {"employees": 2, "report": "CEO"},
        "Senior Director": {"employees": 1, "report": "Senior Vice President"},
        "Director": {"employees": 3, "report": "Vice President"},
        "Senior Manager": {"employees": 2, "report": "Senior Director"},
        "Manager": {"employees": 4, "report": "Director"},
        "Senior Team Lead": {"employees": 2, "report": "Senior Manager"},
        "Team Lead": {"employees": 3, "report": "Senior Team Lead"},
        "Senior Software Engineer": {"employees": 3, "report": "Team Lead"},
        "Software Engineer": {"employees": 3, "report": "Team Lead"},
        "Senior Data Scientist": {"employees": 2, "report": "Team Lead"},
        "Data Scientist": {"employees": 2, "report": "Team Lead"},
        "Senior Product Manager": {"employees": 2, "report": "Senior Director"},
        "Product Manager": {"employees": 2, "report": "Senior Director"},
        "Senior UX/UI Designer": {"employees": 2, "report": "Senior Director"},
        "UX/UI Designer": {"employees": 3, "report": "Senior Director"},
        "Senior QA Engineer": {"employees": 2, "report": "Senior Manager"},
        "QA Engineer": {"employees": 2, "report": "Senior QA Engineer"},
        "Senior Technical Support Specialist": {"employees": 2, "report": "Senior Manager"},
        "Technical Support Specialist": {"employees": 2, "report": "Senior Technical Support Specialist"},
        "Senior Sales Representative": {"employees": 2, "report": "Senior Manager"},
        "Sales Representative": {"employees": 3, "report": "Senior Sales Representative"},
        "Senior Marketing Specialist": {"employees": 6, "report": "Senior Director"},
        "Marketing Specialist": {"employees": 2, "report": "Senior Marketing Specialist"},
        "Senior HR Manager": {"employees": 1, "report": "Senior Director"},
        "HR Manager": {"employees": 2, "report": "Senior HR Manager"},
        "Senior Finance Analyst": {"employees": 1, "report": "Senior Director"},
        "Finance Analyst": {"employees": 2, "report": "Senior Finance Analyst"},
        "Senior Legal Counsel": {"employees": 1, "report": "Senior Director"},
        "Legal Counsel": {"employees": 2, "report": "Senior Legal Counsel"},
        "Senior Administrative Assistant": {"employees": 2, "report": "Senior Manager"},
        "Administrative Assistant": {"employees": 2, "report": "Senior Administrative Assistant"},
        "Financial Controller": {"employees": 2, "report": "CFO"},
        "Corporate Legal Counsel": {"employees": 1, "report": "CFO"},
        "Chief Security Officer": {"employees": 1, "report": "CTO"},
        "Lead Software Architect": {"employees": 1, "report": "CTO"},
        "Operations Manager": {"employees": 2, "report": "COO"}
    },
    "Finance": {
        "Chief Financial Officer": {"employees": 1, "oversees": ["Financial Controller"], "report": None},
        "Financial Controller": {"employees": 2, "oversees": ["Financial Analyst", "Accountant"], "report": "Chief Financial Officer"},
        "Financial Analyst": {"employees": 8,  "report": "Financial Controller"},
        "Investment Banker": {"employees": 4, "oversees": ["Financial Analyst"], "report": "Financial Controller"},
        "Accountant": {"employees": 7,  "report": "Financial Controller"},
        "Risk Manager": {"employees": 2, "oversees": ["Financial Analyst"], "report": "Financial Controller"},
        "Auditor": {"employees": 3,  "report": "Financial Controller"}
    },
    "Healthcare": {
        "Chief Medical Officer": {"employees": 1, "oversees": ["Hospital Administrator"], "report": None},
        "Hospital Administrator": {"employees": 2, "oversees": ["Medical Technologist", "Healthcare Administrator"], "report": "Chief Medical Officer"},
        "Physician": {"employees": 3,  "report": "Lead Physician"},
        "Nurse": {"employees": 3,  "report": "Lead Nurse"},
        "Pharmacist": {"employees": 2,  "report": "Lead Pharmacist"},
        "Medical Technologist": {"employees": 2,  "report": "Hospital Administrator"},
        "Healthcare Administrator": {"employees": 3, "oversees": [""], "report": "Hospital Administrator"},
        "Lead Physician": {"employees": 1, "oversees": ["Pharmacist"], "report": "Healthcare Administrator"},
        "Lead Nurse": {"employees": 1, "oversees": ["Nurse"], "report": "Healthcare Administrator"},
        "Lead Pharmacist": {"employees": 1, "oversees": ["Pharmacist"], "report": "Healthcare Administrator"}
    },
    "Retail": {
        "Chief Executive Officer": {"employees": 1, "oversees": ["Store Manager"], "report": None},
        "Store Manager": {"employees": 10, "oversees": ["Sales Associate", "Visual Merchandiser", "Inventory Manager", "Customer Service Representative"], "report": "Chief Executive Officer"},
        "Sales Associate": {"employees": 30,  "report": "Store Manager"},
        "Visual Merchandiser": {"employees": 5, "oversees": ["Sales Associate"], "report": "Store Manager"},
        "Inventory Manager": {"employees": 2,  "report": "Store Manager"},
        "Customer Service Representative": {"employees": 15,  "report": "Store Manager"}
    }
}


def generate_person(company_role):
    person = {
        "public_identifier": fake.user_name(),
        "profile_pic_url": "https://i.pravatar.cc/300",
        "background_cover_image_url": fake.image_url(),
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "full_name": fake.name(),
        "job_title": company_role,
        "headline": fake.sentence(),
        "summary": fake.paragraph(),
        "country": fake.country_code(representation="alpha-2"),
        "country_full_name": fake.country(),
        "city": fake.city(),
        "connections": random.randint(50, 1000),

    }
    return person


def generate_persons(N):
    persons = []
    for _ in range(N):
        person = generate_person()
        persons.append(person)
    return persons


def generate_company(industry):
    company_name = fake.company()
    employees = []
    for role in enhanced_reporting_structures[industry]:
        for _ in range(enhanced_reporting_structures[industry][role]['employees']):
            employees.append({
                **generate_person(role),
                "reports": enhanced_reporting_structures[industry][role]['report']
            })
    return {'company': company_name, 'employees': employees}


with open('fake_company.json', 'w') as f:
    json.dump(generate_company('Technology'), f, indent=4)
