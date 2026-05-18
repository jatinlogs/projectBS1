# gets a multiple response from the llm and structures it using pydantic
#addition of secure api key using env

import os                                  # 1 for env var handling
from google import genai
from dotenv import load_dotenv           # 2 for loading env variables
from pydantic import BaseModel      # imports attritutes from pydantic
import instructor


load_dotenv() # 3 loading env variables from env file
# the things we need via pydantic to structure resposne frm llm
class CarInfo(BaseModel):
    name: str
    features: list[str]
    launch_date: str

# wrapper to handle list of cars
class CarList(BaseModel):
    cars: list[CarInfo]

prompt = "Find out 10 latest launced cars in the market and provide their names and features with launch dates"

# 2 patching the gemini client with instructor to handle json response and pydantic schema
client = instructor.from_genai(
    client = genai.Client(),
    mode=instructor.Mode.GENAI_STRUCTURED_OUTPUTS # forces json prompts and prevent empty lists error
)

#using instructor format
response: CarList =  client.chat.completions.create(
    model="gemini-2.5-flash",
    messages = [{"role": "user", "content":prompt}], # instructor content is same as openai format
    response_model = CarList # add schema
)

print(response.model_dump_json(indent = 2))