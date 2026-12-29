---
source_url: https://huggingface.co/datasets/notefill/eduadapt/commit/8bb3c561c00f9c478bfaef466e32b3f7d30ebe46
ingested: 2026-12-28
kind: web-capture
title: "Upload README.md with huggingface_hub"
sha256: 2b248ab71645ffb1eb16f4442f9af3451b2c61498cb9bc21c28c2cc8488a0b02
---
#  [Datasets:](https://huggingface.co/datasets) 


# Upload README.md with huggingface\_hub

[Browse files](https://huggingface.co/datasets/notefill/eduadapt/tree/8bb3c561c00f9c478bfaef466e32b3f7d30ebe46)

````
123456789101112131415161718192021222324252627282930313233343536373839404142434445464748495051525354555657585960616263646566676869707172737475767778798081828384858687888990919293949596979899100101102103104105106107108109110111112113114115116117118119120121122123124125126127128129130131132133134135136137138139140141142143144145146147148149150151152153154155156157158159160161162163164165166167168169170171172173174175176177178179180181182183184185186187188189190191192193194195196197198199200201202203204205206207208209210211212213214215216217218219220221222223---license: cc-by-4.0task_categories:- question-answering- multiple-choicelanguage:- entags:- education- k-12- science- adaptive-learning- QApretty_name: EduAdaptsize_categories:- 10K<n<100K---
# EduAdapt: Grade-Level Adaptive Science Education Dataset
## Dataset Description
### Dataset Summary
EduAdapt is a comprehensive educational dataset designed for adaptive learning systems and K-12 science education. The dataset contains question-answer pairs and multiple-choice questions organized by grade level (Grades 1-12) across various scientific disciplines including biology, chemistry, physics, computer science, ecology, medicine, geography, geology, and metrology.
This dataset is particularly useful for:- Building adaptive learning systems that adjust content difficulty based on student grade level- Training question-answering models for educational applications- Developing assessment tools for K-12 science education- Research in educational AI and personalized learning
### Supported Tasks
- **Question Answering (QA)**: Open-ended questions with natural language answers- **Multiple Choice Questions (MCQ)**: Questions with four options and one correct answer- **Educational Assessment**: Grade-appropriate content evaluation- **Adaptive Learning**: Scaffolded learning across different grade levels
### Languages
The dataset is in English (en).
## Dataset Structure
### Data Instances
Each instance in the dataset contains:
```json{  "id": 55602,  "title": "Peanut",  "grade_level": "grade 1 and 2",  "questions": [    {      "type": "qa",      "question": "What can you spread peanut butter on?",      "answer": "You can spread peanut butter on bread, toast, or crackers."    },    {      "type": "mcq",      "question": "What is peanut butter made from?",      "options": [        "Ground dry roasted peanuts",        "Fresh peanuts",        "Peanut oil",        "Peanut shells"      ],      "correct_answer": "Ground dry roasted peanuts"    }  ]}```
### Data Fields
- `id`: Unique identifier for the topic/article- `title`: Title of the educational topic- `grade_level`: Target grade level (e.g., "grade 1 and 2", "grade 3 to 5", "grade 6 to 8", "grade 9 to 12")- `questions`: List of questions associated with the topic  - `type`: Question type ("qa" for question-answer or "mcq" for multiple choice)  - `question`: The question text  - `answer`: The answer text (for QA type)  - `options`: List of four answer options (for MCQ type)  - `correct_answer`: The correct answer from options (for MCQ type)
### Data Splits
The dataset is organized into 29 JSONL files structured by grade level and subject:
#### Grade Levels- **Grades 1-2**: Elementary (ages 6-8)- **Grades 3-5**: Upper Elementary (ages 8-11)- **Grades 6-8**: Middle School (ages 11-14)- **Grades 9-12**: High School (ages 14-18)
#### Subjects- Biology- Chemistry- Physics- Computer Science- Ecology- Medicine- Geography (Grades 6-12)- Geology (Grades 6-12)- Metrology (Grades 6-12)
### Dataset Files
| Grade Level | Subjects ||------------|----------|| Grade 1-2 | biology, chemistry, computer_science, ecology, medicine, physics || Grade 3-5 | biology, chemistry, computer_science, ecology, medicine, physics || Grade 6-8 | biology, chemistry, computer_science, ecology, geography, geology, medicine, metrology, physics || Grade 9-12 | biology, chemistry, computer_science, ecology, geography, geology, medicine, metrology, physics |
## Dataset Creation
### Source Data
The dataset appears to be derived from educational content, with questions and answers designed to align with appropriate grade-level standards and scientific concepts.
### Curation Rationale
This dataset was created to support:1. **Adaptive Learning Systems**: Enable educational platforms to provide grade-appropriate content2. **Progressive Learning**: Allow students to build knowledge across grade levels on the same topics3. **Comprehensive Science Coverage**: Provide diverse scientific content across multiple disciplines4. **Assessment Development**: Support creation of educational assessments and quizzes
### Annotations
Questions are categorized by:- Grade level appropriateness- Subject domain- Question type (QA vs MCQ)
## Considerations for Using the Data
### Recommended Uses
- Training question-answering models for educational applications- Building adaptive learning systems- Developing educational chatbots and tutoring systems- Creating automated assessment tools- Research in educational AI and learning analytics
### Limitations
- Content difficulty may vary within grade level bands- Dataset may not cover all topics in standard K-12 science curricula- Cultural and regional differences in educational standards are not explicitly addressed- Questions may require updates to reflect current scientific understanding
### Educational Context
The dataset is designed with grade-level progression in mind:- **Grades 1-2**: Basic concepts, simple vocabulary, concrete examples- **Grades 3-5**: Intermediate concepts, expanding vocabulary, cause-effect relationships- **Grades 6-8**: Complex topics, scientific terminology, analytical thinking- **Grades 9-12**: Advanced concepts, specialized knowledge, critical analysis
## Additional Information
### Dataset Curators
[Add dataset curator information]
### Licensing Information
This dataset is released under the Creative Commons Attribution 4.0 International (CC BY 4.0) license.
### Citation Information
```bibtex@dataset{eduadapt2025,  title={EduAdapt: Grade-Level Adaptive Science Education Dataset},  author={Notefill},  year={2025},  publisher={Hugging Face},  howpublished={\url{https://huggingface.co/datasets/notefill/eduadapt}}}```
### Contributions
[Add contribution guidelines if applicable]
## Usage Example
```pythonfrom datasets import load_dataset
# Load the entire datasetdataset = load_dataset("notefill/eduadapt")
# Or load specific grade level and subjectfrom datasets import Datasetimport json
# Load specific filedata = []with open("Grade_1_and_2_biology.jsonl", "r") as f:    for line in f:        data.append(json.loads(line))
# Process questionsfor item in data:    print(f"Topic: {item['title']}")    for question in item['questions']:        if question['type'] == 'qa':            print(f"Q: {question['question']}")            print(f"A: {question['answer']}")        elif question['type'] == 'mcq':            print(f"Q: {question['question']}")            print(f"Options: {', '.join(question['options'])}")            print(f"Correct: {question['correct_answer']}")```
## Contact
[Add contact information for questions or feedback]
````
