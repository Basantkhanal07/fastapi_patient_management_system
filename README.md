# 🏥 Patient Management System API
A RESTful API built with FastAPI for managing patient records efficiently. The system supports full CRUD operations along with automatic BMI calculation and patient classification. Data is stored in a JSON file, making it simple and easy to use for learning and demonstration purposes.
## 📌 Project Overview
This API provides endpoints to:
* Create patient records
* Retrieve patient information
* Update existing records
* Delete records
* Sort patients based on health metrics
* Automatically calculate BMI
* Provide BMI-based health classification
## 🚀 Features
✔ Patient Management
* Add new patients
* View all patients
* Retrieve patient by ID
* Update patient details
* Delete patient records

✔ Health Analytics
* Automatic BMI calculation
* BMI classification:
   * Underweight
   * Normal weight
   * Overweight
   * Obese

✔ Data Handling
* JSON-based storage
* Input validation using Pydantic
* Error handling with proper HTTP status codes
## 🛠 Technologies Used
* Python
* FastAPI
* Pydantic
* Uvicorn
* JSON (File-based storage)
## 📌 Example Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/view` | Retrieve all patients |
| GET | `/patient/{patient_id}` | Retrieve patient by ID |
| POST | `/create` | Create new patient |
| PUT | `/update/{patient_id}` | Update patient |
| DELETE | `/delete/{patient_id}` | Delete patient |
| GET | `/sort` | Sort patients by height, weight, or BMI |