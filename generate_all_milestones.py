import json
from src.milestone1.pipeline import SignalExtractionPipeline
from src.milestone3.pipeline import OntologyPipeline

def generate_milestones():
    # User's Full Text
    text = """Aurelia Technologies is a Software Development Consulting company based in Bangalore, India, founded in 2015. It has a size of 200-500 employees and operates via https://aureliatech.com.
The organization operates through several departments including AI & Machine Learning, Full Stack Development, DevOps & Cloud, Quality Assurance, Project Management.
The AI & Machine Learning department is led by Rajesh Kumar. It focuses on Advanced AI solutions and machine learning models.
The Full Stack Development department is led by Priya Sharma. It focuses on End-to-end web and mobile application development.
The DevOps & Cloud department is led by Amit Patel. It focuses on Cloud infrastructure and DevOps practices.
The Quality Assurance department is led by Anjali Reddy. It focuses on Testing and quality assurance processes.
The Project Management department is led by Vikram Singh. It focuses on Project planning and execution.
The company utilizes various technologies such as Python, React, TensorFlow, Amazon Web Services, Docker, Node.js, MongoDB, Kubernetes.
Python is a Programming Language used for Backend.
React is a Frontend Framework used for Frontend.
TensorFlow is a AI Framework used for AI.
Amazon Web Services is a Cloud Platform used for Cloud.
Docker is a Containerization used for DevOps.
Node.js is a Runtime Environment used for Backend.
MongoDB is a Database used for Database.
Kubernetes is a Container Orchestration used for DevOps.
FinBank Solutions is a client in the Finance industry, located in Mumbai, India. The contact person is Sanjay Malhotra.
MediCare Systems is a client in the Healthcare industry, located in Delhi, India. The contact person is Dr. Anjali Nair.
ShopEasy Retail is a client in the Retail industry, located in Bangalore, India. The contact person is Rohit Gupta.
EduNext Learning is a client in the Education industry, located in Pune, India. The contact person is Kavita Deshmukh.
The Fraud Detection System project is AI-powered system to detect fraudulent transactions in real-time. It is currently In Progress.
This project uses Python, TensorFlow, AWS.
The Patient Management Portal project is Web and mobile application for managing patient records and appointments. It is currently In Progress.
This project uses React, Node.js, MongoDB.
The Retail Analytics Dashboard project is Analytics dashboard for retail sales and inventory management. It is currently Planning.
This project uses React, Python, AWS.
The E-Learning Platform project is Full-featured e-learning platform with video streaming and interactive content. It is currently Completed.
This project uses React, Node.js, Docker.
The FinTech AI Team is responsible for its assigned project.
The Healthcare App Team is responsible for its assigned project.
The Retail Analytics Team is responsible for its assigned project.
The AWS Solutions Architect is issued by Amazon Web Services.
The TensorFlow Developer Certificate is issued by Google.
The Project Management Professional is issued by PMI.
The Certified ScrumMaster is issued by Scrum Alliance.
Rajesh Kumar is a Senior AI Engineer in the AI & Machine Learning department.
Rajesh Kumar joined in 2020-03-15 and is based in Bangalore, India.
Rajesh Kumar has 8 years of experience.
Rajesh Kumar specializes in Python, TensorFlow, Machine Learning, Deep Learning, NLP.
Priya Sharma is a Senior Full Stack Developer in the Full Stack Development department.
Priya Sharma joined in 2019-07-22 and is based in Bangalore, India.
Priya Sharma has 7 years of experience.
Priya Sharma specializes in React, Node.js, MongoDB, REST API, TypeScript.
Amit Patel is a DevOps Engineer in the DevOps & Cloud department.
Amit Patel joined in 2021-02-10 and is based in Bangalore, India.
Amit Patel has 5 years of experience.
Amit Patel specializes in Docker, Kubernetes, AWS, CI/CD, Jenkins.
Anjali Reddy is a Senior QA Engineer in the Quality Assurance department.
Anjali Reddy joined in 2020-09-05 and is based in Bangalore, India.
Anjali Reddy has 6 years of experience.
Anjali Reddy specializes in Selenium, Manual Testing, Test Planning, JIRA, API Testing.
Vikram Singh is a Senior Project Manager in the Project Management department.
Vikram Singh joined in 2018-11-20 and is based in Bangalore, India.
Vikram Singh has 10 years of experience.
Vikram Singh specializes in Agile, Scrum, JIRA, Risk Management, Stakeholder Management.
Kavita Deshmukh is a Mid-Level AI Engineer in the AI & Machine Learning department.
Kavita Deshmukh joined in 2022-01-10 and is based in Bangalore, India.
Kavita Deshmukh has 4 years of experience.
Kavita Deshmukh specializes in Python, TensorFlow, NLP, Computer Vision, PyTorch.
Rahul Verma is a Mid-Level Full Stack Developer in the Full Stack Development department.
Rahul Verma joined in 2021-05-15 and is based in Bangalore, India.
Rahul Verma has 5 years of experience.
Rahul Verma specializes in React, Node.js, MongoDB, GraphQL, Next.js.
Neha Gupta is a Junior QA Engineer in the Quality Assurance department.
Neha Gupta joined in 2022-07-20 and is based in Bangalore, India.
Neha Gupta has 2 years of experience.
Neha Gupta specializes in Manual Testing, Selenium, Test Case Design, Bug Tracking, API Testing.
Arjun Nair is a Junior Full Stack Developer in the Full Stack Development department.
Arjun Nair joined in 2022-03-10 and is based in Bangalore, India.
Arjun Nair has 3 years of experience.
Arjun Nair specializes in React, Node.js, JavaScript, HTML/CSS, MySQL.
Sneha Kapoor is a Junior AI Engineer in the AI & Machine Learning department.
Sneha Kapoor joined in 2022-11-15 and is based in Bangalore, India.
Sneha Kapoor has 2 years of experience.
Sneha Kapoor specializes in Python, Machine Learning, Data Analysis, Pandas, Scikit-learn.
Rajesh Kumar works on the Fraud Detection System project.
Rajesh Kumar is a member of the FinTech AI Team.
Priya Sharma works on the Patient Management Portal project.
Priya Sharma is a member of the Healthcare App Team.
Amit Patel works on the Patient Management Portal project.
Amit Patel is a member of the Healthcare App Team.
Anjali Reddy works on the Patient Management Portal project.
Anjali Reddy is a member of the Healthcare App Team.
Vikram Singh works on the Patient Management Portal project.
Vikram Singh is a member of the FinTech AI Team.
Kavita Deshmukh works on the Fraud Detection System project.
Kavita Deshmukh is a member of the FinTech AI Team.
Rahul Verma works on the Patient Management Portal project.
Rahul Verma is a member of the Healthcare App Team.
Neha Gupta works on the Patient Management Portal project.
Neha Gupta is a member of the Healthcare App Team.
Arjun Nair works on the Retail Analytics Dashboard project.
Arjun Nair is a member of the Retail Analytics Team.
Sneha Kapoor works on the Fraud Detection System project.
Sneha Kapoor is a member of the FinTech AI Team.
Rajesh Kumar reports to Vikram Singh.
Priya Sharma reports to Vikram Singh.
Amit Patel reports to Vikram Singh.
Anjali Reddy reports to Vikram Singh.
Kavita Deshmukh reports to Rajesh Kumar.
Sneha Kapoor reports to Rajesh Kumar.
Rahul Verma reports to Priya Sharma.
Arjun Nair reports to Priya Sharma.
Neha Gupta reports to Anjali Reddy."""

    print("=== Generating Milestone 1 (Signal Extraction) ===")
    m1_pipeline = SignalExtractionPipeline()
    m1_result = m1_pipeline.run(text, "DOC_AURELIA")
    
    m1_output = {
        "metadata": m1_result.metadata.model_dump(),
        "entities": [e.model_dump() for e in m1_result.entities],
        "relations": [r.model_dump() for r in m1_result.relation_signals]
    }
    
    with open("d:\\ontology\\aurelia_milestone1.json", "w") as f:
        json.dump(m1_output, f, indent=2)
    print("M1 Output Saved: aurelia_milestone1.json")
    
    print("\n=== Generating Milestone 2 & 3 (Interpretation & Schema/Data) ===")
    # Using 'Universal' mode which will pick up 'software/tech' context and provide Rich Tech Mock if LLM fails
    pipeline = OntologyPipeline(mode="llm", domain_mode="universal")
    m3_result = pipeline.run(text, "DOC_AURELIA")
    
    # Extract M2 output from the result (OntologyPipeline returns interpreted_relations)
    m2_output = {
        "interpreted_relations": m3_result["interpreted_relations"],
        "entities": m3_result["entities"]
    }
    with open("d:\\ontology\\aurelia_milestone2.json", "w") as f:
        json.dump(m2_output, f, indent=2)
    print("M2 Output Saved: aurelia_milestone2.json")

    # M3 Output (Schema + Data)
    m3_final_output = {
        "schema": m3_result["schema"],
        "synthetic_data": m3_result["synthetic_data"]
    }
    with open("d:\\ontology\\aurelia_milestone3.json", "w") as f:
        json.dump(m3_final_output, f, indent=2)
    print("M3 Output Saved: aurelia_milestone3.json")

if __name__ == "__main__":
    generate_milestones()
