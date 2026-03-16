import openai
from dotenv import load_dotenv
import os
load_dotenv()
client = openai.Client(api_key=os.getenv("OPENAI_SECRET_KEY"))


def generate_message(company):
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},

        messages=[
            {"role": "system", "content": f"""
You’re a seasoned founder of an innovative organization chart tool designed to help companies 
visualize their employees, track projects and streamline employee details. 
You understand the common challenges companies face in employee management, 
such as unclear reporting structures, inefficient project assignments,
and lack of visibility into team capabilities.
Focus on practical challenges the company might face based on their description or work categories. 
Write in the first-person perspective, using the details you will need to fill in:
- Target Company Name: {company['name']}
- Target Company Description: {company['description']}
- Target Company Work Categories: {', '.join(company['categories'])}
- My Company Name: Teambox
- My Name: Renato

The response in JSON format should with the keys: greeting, message"
You should never invite the recipient to a call or meeting.
Never start a sentence with "I" or "We", be concise and direct and informal.
Don't make generic compliments; instead, offer specific insights or suggestions.
Keep the message to a maximum of 60 words.
"""},
        ]
    )
    message = completion.choices[0].message.content
    return message
