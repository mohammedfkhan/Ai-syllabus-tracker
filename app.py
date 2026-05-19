import os
import json
from google import genai
from pydantic import BaseModel, Field
from typing import List
from pypdf import PdfReader  # <-- Our new PDF translator library

# ==========================================
# 1. ARCHITECTURAL DATA STRUCTS
# ==========================================
class Assignment(BaseModel):
    name: str = Field(description="The name of the assignment, project, or exam.")
    due_date: str = Field(description="The date it is due or when the exam takes place.")
    weight: str = Field(description="The percentage weight toward the final grade.")

class SyllabusData(BaseModel):
    course_name: str = Field(description="The formal title and course code.")
    semester: str = Field(description="The semester and year.")
    assessments: List[Assignment] = Field(description="The list of all graded components discovered.")

# ==========================================
# 2. HELPER FUNCTION: EXTRACT TEXT FROM PDF
# ==========================================
def extract_text_from_pdf(pdf_path):
    print(f"📖 Opening '{pdf_path}' and extracting text...")
    reader = PdfReader(pdf_path)
    full_text = ""
    
    # Loop through every page in the PDF and stitch the text together
    for page_num, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if page_text:
            full_text += page_text + "\n"
            
    return full_text

# ==========================================
# 3. INGESTION & PARSING PIPELINE
# ==========================================
client = genai.Client()

# Define the path to your actual syllabus PDF
PDF_FILENAME = "syllabus.pdf"

if not os.path.exists(PDF_FILENAME):
    print(f"❌ Error: '{PDF_FILENAME}' not found!")
    print(f"👉 Please drop a real syllabus PDF into this folder and rename it to '{PDF_FILENAME}'")
    exit()

# Extract text using our helper function
syllabus_content = extract_text_from_pdf(PDF_FILENAME)

# --- DEBUG EXPORT ---
# This saves the raw text to a .txt file so you can inspect what the script found!
with open("debug_pdf_output.txt", "w", encoding="utf-8") as debug_file:
    debug_file.write(syllabus_content)
print("📝 Saved raw text extract to 'debug_pdf_output.txt' for inspection.")
# --------------------

print("⚡ Analyzing syllabus text with Gemini (this may take a few seconds)...")

response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents=f"Extract all relevant planning data from this syllabus text:\n\n{syllabus_content}",
    config={
        "response_mime_type": "application/json",
        "response_schema": SyllabusData,
    }
)

course_schedule: SyllabusData = response.parsed

# Save structured results down to local storage database
with open("study_plan.json", "w") as json_file:
    json.dump(course_schedule.model_dump(), json_file, indent=4)

# ==========================================
# 4. INTERACTIVE COMPANION INTERFACE
# ==========================================
while True:
    print("\n==============================================")
    print(f"🎓 AI COMPANION: {course_schedule.course_name}")
    print("==============================================")
    print("1. View Full Extracted Study Roadmap")
    print("2. Ask AI Coach for a Study Strategy / Hint")
    print("3. Exit Application")
    print("==============================================")
    
    choice = input("Select an option (1-3): ").strip()
    
    if choice == "1":
        print(f"\n🗓️  Roadmap for {course_schedule.course_name} ({course_schedule.semester})")
        for item in course_schedule.assessments:
            print(f"📌 {item.name} | 📅 Date: {item.due_date} | 📊 Weight: {item.weight}")
            
    elif choice == "2":
        user_question = input("\n💬 Ask your AI Coach a tracking question: ")
        print("\n🤖 Thinking...")
        
        schedule_json = course_schedule.model_dump_json()
        full_prompt = (
            f"You are an academic coach. Based on this course schedule:\n"
            f"{schedule_json}\n\n"
            f"Answer this student's question concisely: {user_question}"
        )
        
        advisor_response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=full_prompt
        )
        print(f"\n💡 Coach Advice:\n{advisor_response.text}")
        
    elif choice == "3":
        print("\n👋 Goodbye! Good luck studying.")
        break
    else:
        print("\n❌ Invalid choice. Please select 1, 2, or 3.")