

import os                               
from google import genai
from dotenv import load_dotenv          
from pydantic import BaseModel     
import instructor

# import sql alchemy components
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

load_dotenv()

# pydantic models to structure llm response

class CarInfo(BaseModel):
    name: str
    features: list[str]
    launch_date: str

class CarList(BaseModel):
    cars: list[CarInfo]

# SQLalchemy setup --------------------
Base = declarative_base()

class DBCar(Base):
    __tablename__ = 'cars'
    id = Column(Integer, primary_key = True)
    name = Column(String)
    launch_date = Column(String)
    #linking the features to the car using relationship
    features = relationship("DBFeatures", back_populates="car" , cascade = "all, delete-orphan")

class DBFeatures(Base):
    __tablename__ = 'features'
    id = Column(Integer, primary_key = True, autoincrement= True)
    car_id = Column(Integer, ForeignKey('cars.id'), nullable=False)
    feature_text = Column(String, nullable=False)
    # Reverse relationship
    car = relationship("DBCar", back_populates="features")

#Initializing database
DATABASE_URL = "sqlite:///cars.db"
engine = create_engine(DATABASE_URL, echo=False) # Set echo=True to see raw SQL logs
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create the tables if they don't exist yet
Base.metadata.create_all(bind=engine)


#LLM Extraction ------

prompt = "Find out 10 latest launced cars in the market and provide their names and features with launch dates"

client = instructor.from_genai(
    client = genai.Client(),
    mode=instructor.Mode.GENAI_STRUCTURED_OUTPUTS 
)

response: CarList =  client.chat.completions.create(
    model="gemini-2.5-flash",
    messages = [{"role": "user", "content":prompt}], 
    response_model = CarList 
)

print(response.model_dump_json(indent = 2))

# saving to a local database 

# create secure server
db = SessionLocal()

try:
    # Loop through the validated Pydantic data returned by Gemini
    for car_data in response.cars:
        # Create a car row
        new_car = DBCar(
            name=car_data.name,
            launch_date=car_data.launch_date
        )
        
        # Create feature rows and link them automatically
        for feature_str in car_data.features:
            new_feature = DBFeatures(feature_text=feature_str)
            new_car.features.append(new_feature)
            
        # Add the complete object to the session
        db.add(new_car)
        
    # Commit saves everything safely to the local disk
    db.commit()
    print("Successfully saved LLM data to local SQLite database (cars.db)!")

except Exception as e:
    db.rollback() # Undo changes if an error occurs
    print(f"An error occurred: {e}")

finally:
    db.close() # Always close the database connection