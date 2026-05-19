# 🎓 Smart Syllabus Ingestion Pipeline & AI Coach

An automated data engineering pipeline that ingests messy, unorganized university syllabus PDFs, applies strict data structure validation using Pydantic, and exposes a stateful command-line interface for context-aware academic coaching.

---

## 🛠️ Tech Stack & Architecture

* **Language:** Python 3.13+
* **AI Engine:** Google GenAI SDK (`gemini-2.5-flash`)
* **Data Validation:** Pydantic v2 (Strict Schema Enforcement)
* **Document Parsing:** PyPDF (Stream Sanitization)
* **Storage Layer:** Local JSON Serialization

---

## 🚀 Key Engineering Features

### 1. Streamlined Ingestion & Token Optimization
Raw university syllabi contain significant text bloat (e.g., standard campus policies, maps, university disclosures). To optimize network latency, decrease token usage, and reduce external API consumption costs, the preprocessing pipeline applies a structural execution filter using `pypdf`, targeting only the high-priority introductory pages containing core grading configurations.

### 2. Deterministic Structured Outputs (Pydantic Validation)
Standard LLM text completions are inherently probabilistic and prone to structural variation, making them unreliable for backend application systems. To enforce absolute determinism, this pipeline injects an object blueprint directly into the Gemini model configuration layer. The cloud model is mathematically constrained during token generation to output valid JSON matching the exact system properties:

```python
class Assignment(BaseModel):
    name: str = Field(description="The name of the assignment, project, or exam.")
    due_date: str = Field(description="The date it is due or when the exam takes place.")
    weight: str = Field(description="The percentage weight toward the final grade.")

class SyllabusData(BaseModel):
    course_name: str = Field(description="The formal title and course code.")
    semester: str = Field(description="The semester and year.")
    assessments: List[Assignment] = Field(description="The list of all graded components discovered.")
