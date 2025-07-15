from langchain.tools import tool
from pydantic import BaseModel, Field


class SalaryInput(BaseModel):
    job_title: str = Field(description="The specific job title to search for.")
    location: str = Field(description="The city or region for the salary data.")


class JobTrendInput(BaseModel):
    sector: str = Field(description="The industry sector to check for trends.")


class TrainingCourseInput(BaseModel):
    skill: str = Field(description="The skill to find relevant training courses for.")


@tool(args_schema=SalaryInput)
def get_salary_data(job_title: str, location: str) -> str:
    """Fetches the estimated salary for a given job title in a specific location."""
    print(
        f"Tool called: get_salary_data(job_title='{job_title}', location='{location}')"
    )
    return f"The estimated salary for a {job_title} in {location} is between $85,000 and $125,000 per year."


@tool(args_schema=JobTrendInput)
def get_current_job_trends(sector: str) -> str:
    """Provides current job market trends for a specified industry sector."""
    print(f"Tool called: get_current_job_trends(sector='{sector}')")
    if "tech" in sector.lower():
        return "In the tech sector, there is high demand for AI/ML Engineers, Cloud Architects, and Cybersecurity Analysts."
    return f"Trends for the {sector} sector are stable."


@tool(args_schema=TrainingCourseInput)
def find_relevant_training_courses(skill: str) -> list[str]:
    """Finds and suggests relevant online training courses for a given skill."""
    print(f"Tool called: find_relevant_training_courses(skill='{skill}')")
    return [
        f"Advanced {skill} Bootcamp - Coursera",
        f"Mastering {skill} for Professionals - Udemy",
    ]
