from collections import defaultdict
import json
from typing import Dict, List, Optional
from pprint import pprint
from pydantic import BaseModel


def read_companies_db():
    with open('./dataset_companies.json', 'r', encoding='utf-8') as f:
        return json.load(f)


def read_persons_db():
    with open('./dataset_persons.json', 'r') as f:
        return json.load(f)


companies = read_companies_db()
persons = read_persons_db()

#


class Experience(BaseModel):
    starts_at: Optional[dict]
    ends_at: Optional[dict]
    company: Optional[str]
    company_linkedin_profile_url: Optional[str]
    title: Optional[str]
    description: Optional[str]
    location: Optional[str]
    logo_url: Optional[str]

    def __post_init__(self):
        self.company = self.company.encode('ascii','ignore').strip()

class Education(BaseModel):
    starts_at: Optional[dict]
    ends_at: Optional[dict]
    field_of_study: Optional[str]
    degree_name: Optional[str]
    school: Optional[str]
    school_linkedin_profile_url: Optional[str]
    description: Optional[str]
    logo_url: Optional[str]


class VolunteerWork(BaseModel):
    starts_at: Optional[dict]
    ends_at: Optional[dict]
    cause: Optional[str]
    company: Optional[str]
    company_linkedin_profile_url: Optional[str]
    title: Optional[str]
    description: Optional[str]
    logo_url: Optional[str]


class PeopleAlsoViewed(BaseModel):
    link: Optional[str]
    name: Optional[str]
    summary: Optional[str]
    location: Optional[str]


class Activity(BaseModel):
    title: Optional[str]
    link: Optional[str]
    activity_status: Optional[str]


class SimilarlyNamedProfile(BaseModel):
    name: Optional[str]
    link: Optional[str]
    summary: Optional[str]
    location: Optional[str]


class Group(BaseModel):
    profile_pic_url: Optional[str]
    name: Optional[str]
    url: Optional[str]


class Person(BaseModel):
    public_identifier: Optional[str]
    profile_pic_url: Optional[str]
    background_cover_image_url: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    full_name: Optional[str]
    occupation: Optional[str]
    headline: Optional[str]
    summary: Optional[str]
    country: Optional[str]
    country_full_name: Optional[str]
    city: Optional[str]
    state: Optional[str]
    experiences: List[Experience]
    education: List[Education]
    languages: Optional[List[str]]
    accomplishment_organisations: Optional[List[Optional[dict]]]
    accomplishment_publications: Optional[List[Optional[dict]]]
    accomplishment_honors_awards: Optional[List[Optional[dict]]]
    accomplishment_patents: Optional[List[Optional[dict]]]
    accomplishment_courses: Optional[List[Optional[dict]]]
    accomplishment_projects: Optional[List[Optional[dict]]]
    accomplishment_test_scores: Optional[List[Optional[dict]]]
    volunteer_work: List[VolunteerWork]
    certifications: Optional[List[Optional[dict]]]
    connections: Optional[int]
    people_also_viewed: List[PeopleAlsoViewed]
    recommendations: Optional[List[Optional[str]]]
    activities: List[Activity]
    similarly_named_profiles: List[SimilarlyNamedProfile]
    articles: Optional[List[Optional[dict]]]
    groups: List[Group]
    skills: Optional[List[Optional[str]]]
    inferred_salary: Optional[str]
    github: Optional[str]
    facebook: Optional[str]
    gender: Optional[str]
    birth_date: Optional[str]
    industry: Optional[str]
    interests: Optional[List[str]]


class HQ(BaseModel):
    country: Optional[str]
    city: Optional[str]
    postal_code: Optional[str]
    line_1: Optional[str]
    is_hq: bool
    state: Optional[str]


class Location(BaseModel):
    country: Optional[str]
    city: Optional[str]
    postal_code: Optional[str]
    line_1: Optional[str]
    is_hq: bool
    state: Optional[str]


class SimilarCompany(BaseModel):
    name: Optional[str]
    link: Optional[str]
    industry: Optional[str]
    location: Optional[str]


class Company(BaseModel):
    linkedin_internal_id: Optional[str]
    description: Optional[str]
    website: Optional[str]
    industry: Optional[str]
    company_size: List[Optional[int]]
    company_size_on_linkedin: Optional[int]
    hq: HQ
    company_type: Optional[str]
    founded_year: Optional[int]
    specialities: List[str]
    locations: List[Location]
    name: Optional[str]
    tagline: Optional[str]
    universal_name_id: Optional[str]
    profile_pic_url: Optional[str]
    background_cover_image_url: Optional[str]
    search_id: Optional[str]
    similar_companies: List[SimilarCompany]
    updates: List[Optional[dict]]
    follower_count: Optional[int]

    def __post_init__(self):
        self.name = self.name.encode('ascii','ignore').strip()

persons = [Person(**person) for person in persons]
companies = [Company(**company) for company in companies]
companies_dict = {company.name: company for company in companies}


persons_currently_working = [
    person for person in persons if person.experiences and person.experiences[-1].ends_at is None]


companies_persons = {}

for person in persons_currently_working:
    if person.experiences[-1].company:
        if person.experiences[-1].company in companies_persons:
            companies_persons[person.experiences[-1]
                              .company]["employees"].append(person)
        else:
            companies_persons[person.experiences[-1].company] = {
                "employees": [person],
                "company_info": companies_dict.get(person.experiences[-1].company_linkedin_profile_url)
            }


sorted_companies_persons = sorted(
    companies_persons.items(), key=lambda x: len(x[1]))


print("Top 10 companies with most employees:")
for company, data in reversed(sorted_companies_persons):
    print(f"{company}: {len(data['employees'])}")
