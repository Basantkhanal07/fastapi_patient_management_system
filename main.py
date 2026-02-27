from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field,computed_field
from typing import Annotated, Literal, Optional
import json


app = FastAPI()

# Defining the Paatient pydentic model
class Patient(BaseModel):
    id: Annotated[str, Field(..., description="Unique identifier for the patient", example='P001')]
    name: Annotated[str, Field(..., description="Name of the patient")]
    city: Annotated[str, Field(..., description="City of residence of the patient")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age of the patient")]
    gender: Annotated[Literal["Male", "Female", "Other"], Field(..., description="Gender of the patient")]
    height: Annotated[float, Field(..., gt=0, description="Height of the patient in centimeters")]  
    weight: Annotated[float, Field(..., gt=0, description="Weight of the patient in kilograms")]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi= round(self.weight / (self.height ** 2), 2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)-> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal weight"
        elif self.bmi< 30:
            return "Overweight"
        else:
            return "Obese"

# Defining the PatientUpdate pydantic model for updating patient records
# All fields are optional since the user may want to update only a subset of the patient's information
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal["Male", "Female", "Other"]], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]
    

# Function to load patient data from JSON file
def load_data():
    with open("patient.json", "r") as file:
        data = json.load(file)
    return data

# Function to save patient data to JSON file
def save_data(data):
    with open("patient.json", "w") as file:
        json.dump(data, file)

@app.get("/")
def hello():
    return {"message": "Patients Management System API"}

@app.get("/about")
def about():
    return {"message": "A fully functional API for managing patient records."}

# Endpoint to view patient data
@app.get("/view")
def view():
    data = load_data()
    return data

# Endpoint to view a specific patient by ID
@app.get('/patient/{patient_id}')
def view_patient(patient_id: str):
    #load all the patient data
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")

# Endpoint to sort patients based on height, weight, or bmi

@app.get('/sort')
def sort_patients(sort_by: str = Query(..., description="Sort on the basis of height, weight, bmi"), order: str= Query("asc", description="Sort in asc or desc order")):
    
    valid_fields = ["height", "weight", "bmi"]

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort_by value. Must be one of {valid_fields}")
    
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order value. Must be 'asc' or 'desc'")
    
    data = load_data()

    sort_order = True if order == "asc" else False
    
# Sort the data based on the specified field and order
    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data

@app.post('/create')
def create_patient(patient: Patient):
    
    # Load existing patient data
    data = load_data()

    # Check if the patient ID already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")  
    
    # Add the new patient to the database
    data[patient.id] = patient.model_dump(exclude=['id'])  #convert the patient object to a dictionary and exclude the id field since it's already used as the key

# Save the updated data back to the JSON file
    save_data(data)

    return JSONResponse(status_code=201, content={"message": "Patient created successfully"})

# Endpoint to update patient data
@app.put('/update/{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate):
    
    # Load existing patient data
    data = load_data()

    # Check if the patient ID exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")  
    
    # Get the existing patient information
    existing_patient_info = data[patient_id]

    # Update the existing patient information with the new data provided in the request body
    # The model_dump method is used to convert the PatientUpdate object into a dictionary, and exclude_unset=True ensures that only the fields that were provided in the request body are included in the resulting dictionary. This way, we can update only the fields that were specified by the user without affecting the other fields of the patient record.
    updated_patient_info= patient_update.model_dump(exclude_unset=True)
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    # Ensure the patient ID remains unchanged
    existing_patient_info['id'] = patient_id  

    # Create a Patient object from the updated patient information
    patient_pydentic_obj = Patient(**existing_patient_info)  

    # Convert the Patient object back to a dictionary to ensure that the computed fields (bmi and verdict) are included in the updated patient information
    existing_patient_info = patient_pydentic_obj.model_dump() 

    #Adding the dict to database
    data[patient_id] = existing_patient_info

    # Save the updated data back to the JSON file
    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Patient updated successfully"})

# Endpoint to delete a patient record
@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    
    # Load existing patient data
    data = load_data()

    # Check if the patient ID exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")  
    
    # Remove the patient from the database
    del data[patient_id]

    # Save the updated data back to the JSON file
    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Patient deleted successfully"})