

import os                               
from google import genai
from pypdf import PdfReader  # 1 importing pdf reader
from dotenv import load_dotenv         
from pydantic import BaseModel      
import instructor


load_dotenv() # Loading env variables from env file

# the things we need via pydantic to structure resposne frm llm
class ResumeInfo(BaseModel):
    name: str
    skills: list[str]
    education: str

# wrapper to handle list of resumes
class ResumeList(BaseModel):
    resumes: list[ResumeInfo]

reader = PdfReader("resume.pdf") # 2 reading pdf

page = reader.pages[0] # 3 getting first page of pdf
text = page.extract_text() # 4 extracting text from page

prompt = f"Extract the name, skills , education details from the following resume: {text}" # 5 creating prompt with extracted text

# patching the gemini client with instructor to handle json response and pydantic schema
client = instructor.from_genai(
    client = genai.Client(),
    mode=instructor.Mode.GENAI_STRUCTURED_OUTPUTS # forces json prompts and prevent empty lists error
)

#using instructor format
response: ResumeList =  client.chat.completions.create(
    model="gemini-2.5-flash",
    messages = [{"role": "user", "content":prompt}], # instructor content is same as openai format
    response_model = ResumeList # add schema
)

print(response.model_dump_json(indent = 2))