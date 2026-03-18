import json
import os

def main():
    # 1. Define Schema
    schema = {
      "version": "2.0",
      "description": "Expanded ontology schema for Aurelia Technologies consulting company",
      "node_types": {
        "Person": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "email": { "type": "string" },
            "phone": { "type": "string" },
            "headline": { "type": "string" },
            "summary": { "type": "string" },
            "experience_years": { "type": "integer" },
            "education": { "type": "string" },
            "location": { "type": "string" },
            "date_joined": { "type": "string" },
            "skills": { "type": "array", "items": { "$ref": "#/node_types/Skill" } },
            "goals": { "type": "array", "items": { "$ref": "#/node_types/Goal" } },
            "roles": { "type": "array", "items": { "$ref": "#/node_types/Role" } },
            "certifications": { "type": "array", "items": { "$ref": "#/node_types/Certification" } },
            "department": { "type": "string" }
          }
        },
        "Skill": {
          "properties": {
            "name": { "type": "string" },
            "level": { "type": "string" },
            "category": { "type": "string" },
            "years_experience": { "type": "integer" }
          }
        },
        "Technology": {
          "properties": {
            "name": { "type": "string" },
            "type": { "type": "string" },
            "category": { "type": "string" },
            "description": { "type": "string" }
          }
        },
        "Goal": {
          "properties": {
            "title": { "type": "string" },
            "goal_type": { "type": "string" },
            "priority": { "type": "string" },
            "timeframe": { "type": "string" },
            "description": { "type": "string" }
          }
        },
        "Organization": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "industry": { "type": "string" },
            "size": { "type": "string" },
            "location": { "type": "string" },
            "founded_year": { "type": "integer" },
            "website": { "type": "string" }
          }
        },
        "Department": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "description": { "type": "string" },
            "head": { "type": "string" }
          }
        },
        "Role": {
          "properties": {
            "id": { "type": "string" },
            "title": { "type": "string" },
            "department": { "type": "string" },
            "level": { "type": "string" },
            "required_skills": { "type": "array", "items": { "$ref": "#/node_types/Skill" } },
            "responsibilities": { "type": "array", "items": { "type": "string" } }
          }
        },
        "Project": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "description": { "type": "string" },
            "status": { "type": "string" },
            "start_date": { "type": "string" },
            "end_date": { "type": "string" },
            "budget": { "type": "string" },
            "technologies": { "type": "array", "items": { "$ref": "#/node_types/Technology" } }
          }
        },
        "Client": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "industry": { "type": "string" },
            "location": { "type": "string" },
            "size": { "type": "string" },
            "contact_person": { "type": "string" }
          }
        },
        "Team": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "type": { "type": "string" },
            "project_id": { "type": "string" }
          }
        },
        "Certification": {
          "properties": {
            "id": { "type": "string" },
            "name": { "type": "string" },
            "issuing_organization": { "type": "string" },
            "date_obtained": { "type": "string" },
            "valid_until": { "type": "string" }
          }
        },
        "Experience": {
          "properties": {
            "id": { "type": "string" },
            "company": { "type": "string" },
            "position": { "type": "string" },
            "start_date": { "type": "string" },
            "end_date": { "type": "string" },
            "description": { "type": "string" }
          }
        }
      },
      "relationships": {
        "HAS_SKILL": { "from": "Person", "to": "Skill" },
        "HAS_GOAL": { "from": "Person", "to": "Goal" },
        "BELONGS_TO": { "from": "Person", "to": "Department" },
        "EMPLOYED_BY": { "from": "Person", "to": "Organization" },
        "WORKS_IN": { "from": "Department", "to": "Organization" },
        "HAS_ROLE": { "from": "Person", "to": "Role" },
        "REQUIRES_SKILL": { "from": "Role", "to": "Skill" },
        "WORKS_ON": { "from": "Person", "to": "Project" },
        "ASSIGNED_TO": { "from": "Project", "to": "Team" },
        "MEMBER_OF": { "from": "Person", "to": "Team" },
        "CLIENT_OF": { "from": "Client", "to": "Project" },
        "USES_TECHNOLOGY": { "from": "Project", "to": "Technology" },
        "HAS_CERTIFICATION": { "from": "Person", "to": "Certification" },
        "HAS_EXPERIENCE": { "from": "Person", "to": "Experience" },
        "LEADS": { "from": "Person", "to": "Project" },
        "MANAGES": { "from": "Person", "to": "Department" },
        "REPORTS_TO": { "from": "Person", "to": "Person" }
      }
    }

    # 2. Define Data
    data = {
      "organization": {
        "id": "aurelia_tech",
        "type": "Organization",
        "name": "Aurelia Technologies",
        "industry": "Software Development Consulting",
        "size": "200-500",
        "location": "Bangalore, India",
        "founded_year": 2015,
        "website": "https://aureliatech.com"
      },
      "departments": [
        {
          "id": "dept_ai",
          "type": "Department",
          "name": "AI & Machine Learning",
          "description": "Advanced AI solutions and machine learning models",
          "head": "Rajesh Kumar"
        },
        {
          "id": "dept_fullstack",
          "type": "Department",
          "name": "Full Stack Development",
          "description": "End-to-end web and mobile application development",
          "head": "Priya Sharma"
        },
        {
          "id": "dept_devops",
          "type": "Department",
          "name": "DevOps & Cloud",
          "description": "Cloud infrastructure and DevOps practices",
          "head": "Amit Patel"
        },
        {
          "id": "dept_qa",
          "type": "Department",
          "name": "Quality Assurance",
          "description": "Testing and quality assurance processes",
          "head": "Anjali Reddy"
        },
        {
          "id": "dept_pm",
          "type": "Department",
          "name": "Project Management",
          "description": "Project planning and execution",
          "head": "Vikram Singh"
        }
      ],
      "roles": [
        {
          "id": "role_ai_senior",
          "type": "Role",
          "title": "Senior AI Engineer",
          "department": "AI & Machine Learning",
          "level": "Senior",
          "required_skills": [
            { "name": "Python", "level": "expert", "category": "Programming" },
            { "name": "TensorFlow", "level": "expert", "category": "AI Framework" },
            { "name": "Machine Learning", "level": "expert", "category": "AI" },
            { "name": "Deep Learning", "level": "advanced", "category": "AI" }
          ],
          "responsibilities": [
            "Design and implement ML models",
            "Lead AI project teams",
            "Research new AI techniques"
          ]
        },
        {
          "id": "role_fs_senior",
          "type": "Role",
          "title": "Senior Full Stack Developer",
          "department": "Full Stack Development",
          "level": "Senior",
          "required_skills": [
            { "name": "React", "level": "expert", "category": "Frontend" },
            { "name": "Node.js", "level": "expert", "category": "Backend" },
            { "name": "MongoDB", "level": "advanced", "category": "Database" },
            { "name": "REST API", "level": "expert", "category": "Backend" }
          ],
          "responsibilities": [
            "Develop end-to-end applications",
            "Mentor junior developers",
            "Architect scalable solutions"
          ]
        },
        {
          "id": "role_devops_mid",
          "type": "Role",
          "title": "DevOps Engineer",
          "department": "DevOps & Cloud",
          "level": "Mid",
          "required_skills": [
            { "name": "Docker", "level": "advanced", "category": "DevOps" },
            { "name": "Kubernetes", "level": "intermediate", "category": "DevOps" },
            { "name": "AWS", "level": "advanced", "category": "Cloud" },
            { "name": "CI/CD", "level": "advanced", "category": "DevOps" }
          ],
          "responsibilities": [
            "Implement CI/CD pipelines",
            "Manage cloud infrastructure",
            "Monitor system performance"
          ]
        },
        {
          "id": "role_pm_senior",
          "type": "Role",
          "title": "Senior Project Manager",
          "department": "Project Management",
          "level": "Senior",
          "required_skills": [
            { "name": "Agile", "level": "expert", "category": "Methodology" },
            { "name": "Scrum", "level": "expert", "category": "Methodology" },
            { "name": "JIRA", "level": "advanced", "category": "Tools" },
            { "name": "Risk Management", "level": "advanced", "category": "Management" }
          ],
          "responsibilities": [
            "Lead project planning and execution",
            "Manage client relationships",
            "Ensure project delivery on time"
          ]
        }
      ],
      "technologies": [
        { "id": "tech_python", "type": "Technology", "name": "Python", "type": "Programming Language", "category": "Backend", "description": "High-level programming language for AI and backend development" },
        { "id": "tech_react", "type": "Technology", "name": "React", "type": "Frontend Framework", "category": "Frontend", "description": "JavaScript library for building user interfaces" },
        { "id": "tech_tensorflow", "type": "Technology", "name": "TensorFlow", "type": "AI Framework", "category": "AI", "description": "Open-source machine learning framework" },
        { "id": "tech_aws", "type": "Technology", "name": "Amazon Web Services", "type": "Cloud Platform", "category": "Cloud", "description": "Comprehensive cloud computing platform" },
        { "id": "tech_docker", "type": "Technology", "name": "Docker", "type": "Containerization", "category": "DevOps", "description": "Platform for developing and running applications in containers" },
        { "id": "tech_nodejs", "type": "Technology", "name": "Node.js", "type": "Runtime Environment", "category": "Backend", "description": "JavaScript runtime built on Chrome's V8 JavaScript engine" },
        { "id": "tech_mongodb", "type": "Technology", "name": "MongoDB", "type": "Database", "category": "Database", "description": "NoSQL document-oriented database" },
        { "id": "tech_kubernetes", "type": "Technology", "name": "Kubernetes", "type": "Container Orchestration", "category": "DevOps", "description": "Open-source container orchestration platform" }
      ],
      "clients": [
        { "id": "client_fintech", "type": "Client", "name": "FinBank Solutions", "industry": "Finance", "location": "Mumbai, India", "size": "1000-5000", "contact_person": "Sanjay Malhotra" },
        { "id": "client_healthcare", "type": "Client", "name": "MediCare Systems", "industry": "Healthcare", "location": "Delhi, India", "size": "500-1000", "contact_person": "Dr. Anjali Nair" },
        { "id": "client_retail", "type": "Client", "name": "ShopEasy Retail", "industry": "Retail", "location": "Bangalore, India", "size": "5000-10000", "contact_person": "Rohit Gupta" },
        { "id": "client_edtech", "type": "Client", "name": "EduNext Learning", "industry": "Education", "location": "Pune, India", "size": "100-500", "contact_person": "Kavita Deshmukh" }
      ],
      "projects": [
        {
          "id": "proj_fintech_ai",
          "type": "Project",
          "name": "Fraud Detection System",
          "description": "AI-powered system to detect fraudulent transactions in real-time",
          "status": "In Progress",
          "start_date": "2023-01-15",
          "end_date": "2023-12-31",
          "budget": "$500,000",
          "technologies": [
            { "name": "Python", "type": "Programming Language", "category": "Backend" },
            { "name": "TensorFlow", "type": "AI Framework", "category": "AI" },
            { "name": "AWS", "type": "Cloud Platform", "category": "Cloud" }
          ]
        },
        {
          "id": "proj_healthcare_app",
          "type": "Project",
          "name": "Patient Management Portal",
          "description": "Web and mobile application for managing patient records and appointments",
          "status": "In Progress",
          "start_date": "2023-03-01",
          "end_date": "2023-11-30",
          "budget": "$350,000",
          "technologies": [
            { "name": "React", "type": "Frontend Framework", "category": "Frontend" },
            { "name": "Node.js", "type": "Runtime Environment", "category": "Backend" },
            { "name": "MongoDB", "type": "Database", "category": "Database" }
          ]
        },
        {
          "id": "proj_retail_analytics",
          "type": "Project",
          "name": "Retail Analytics Dashboard",
          "description": "Analytics dashboard for retail sales and inventory management",
          "status": "Planning",
          "start_date": "2023-06-01",
          "end_date": "2024-02-28",
          "budget": "$400,000",
          "technologies": [
            { "name": "React", "type": "Frontend Framework", "category": "Frontend" },
            { "name": "Python", "type": "Programming Language", "category": "Backend" },
            { "name": "AWS", "type": "Cloud Platform", "category": "Cloud" }
          ]
        },
        {
          "id": "proj_edtech_platform",
          "type": "Project",
          "name": "E-Learning Platform",
          "description": "Full-featured e-learning platform with video streaming and interactive content",
          "status": "Completed",
          "start_date": "2022-09-01",
          "end_date": "2023-04-30",
          "budget": "$450,000",
          "technologies": [
            { "name": "React", "type": "Frontend Framework", "category": "Frontend" },
            { "name": "Node.js", "type": "Runtime Environment", "category": "Backend" },
            { "name": "Docker", "type": "Containerization", "category": "DevOps" }
          ]
        }
      ],
      "teams": [
        { "id": "team_fintech", "type": "Team", "name": "FinTech AI Team", "type": "Project Team", "project_id": "proj_fintech_ai" },
        { "id": "team_healthcare", "type": "Team", "name": "Healthcare App Team", "type": "Project Team", "project_id": "proj_healthcare_app" },
        { "id": "team_retail", "type": "Team", "name": "Retail Analytics Team", "type": "Project Team", "project_id": "proj_retail_analytics" }
      ],
      "certifications": [
        { "id": "cert_aws_solutions", "type": "Certification", "name": "AWS Solutions Architect", "issuing_organization": "Amazon Web Services", "date_obtained": "2022-05-15", "valid_until": "2025-05-15" },
        { "id": "cert_tensorflow_dev", "type": "Certification", "name": "TensorFlow Developer Certificate", "issuing_organization": "Google", "date_obtained": "2022-08-20", "valid_until": "2024-08-20" },
        { "id": "cert_pmp", "type": "Certification", "name": "Project Management Professional", "issuing_organization": "PMI", "date_obtained": "2021-11-10", "valid_until": "2024-11-10" },
        { "id": "cert_csm", "type": "Certification", "name": "Certified ScrumMaster", "issuing_organization": "Scrum Alliance", "date_obtained": "2022-02-28", "valid_until": "2024-02-28" }
      ],
      "persons": [
        {
          "id": "p_rajesh",
          "type": "Person",
          "name": "Rajesh Kumar",
          "email": "rajesh.kumar@aureliatech.com",
          "phone": "+91-9876543210",
          "headline": "Senior AI Engineer",
          "summary": "Expert in machine learning and deep learning with 8 years of experience in developing AI solutions for various industries.",
          "experience_years": 8,
          "education": "M.Tech in Computer Science, IIT Bombay",
          "location": "Bangalore, India",
          "date_joined": "2020-03-15",
          "skills": [
            { "name": "Python", "level": "expert", "category": "Programming", "years_experience": 8 },
            { "name": "TensorFlow", "level": "expert", "category": "AI Framework", "years_experience": 5 },
            { "name": "Machine Learning", "level": "expert", "category": "AI", "years_experience": 7 },
            { "name": "Deep Learning", "level": "advanced", "category": "AI", "years_experience": 5 },
            { "name": "NLP", "level": "advanced", "category": "AI", "years_experience": 4 }
          ],
          "goals": [
            { "title": "Lead AI research team", "goal_type": "career", "priority": "high", "timeframe": "2 years", "description": "Become head of AI research division and drive innovation" }
          ],
          "roles": [
            { "id": "role_ai_senior", "title": "Senior AI Engineer", "department": "AI & Machine Learning", "level": "Senior" }
          ],
          "certifications": [
            { "id": "cert_tensorflow_dev", "name": "TensorFlow Developer Certificate", "issuing_organization": "Google", "date_obtained": "2022-08-20", "valid_until": "2024-08-20" }
          ],
          "department": "AI & Machine Learning"
        },
        { "id": "p_priya", "type": "Person", "name": "Priya Sharma", "email": "priya.sharma@aureliatech.com", "phone": "+91-9876543211", "headline": "Senior Full Stack Developer", "summary": "Full stack developer with 7 years of experience in building scalable web applications using modern JavaScript technologies.", "experience_years": 7, "education": "B.Tech in Computer Science, NIT Delhi", "location": "Bangalore, India", "date_joined": "2019-07-22", "skills": [ { "name": "React", "level": "expert", "category": "Frontend", "years_experience": 6 }, { "name": "Node.js", "level": "expert", "category": "Backend", "years_experience": 6 }, { "name": "MongoDB", "level": "advanced", "category": "Database", "years_experience": 5 }, { "name": "REST API", "level": "expert", "category": "Backend", "years_experience": 6 }, { "name": "TypeScript", "level": "advanced", "category": "Programming", "years_experience": 4 } ], "goals": [ { "title": "Become Technical Architect", "goal_type": "career", "priority": "high", "timeframe": "3 years", "description": "Lead architecture decisions for complex projects" } ], "roles": [ { "id": "role_fs_senior", "title": "Senior Full Stack Developer", "department": "Full Stack Development", "level": "Senior" } ], "certifications": [], "department": "Full Stack Development" },
        { "id": "p_amit", "type": "Person", "name": "Amit Patel", "email": "amit.patel@aureliatech.com", "phone": "+91-9876543212", "headline": "DevOps Engineer", "summary": "DevOps engineer with 5 years of experience in implementing CI/CD pipelines and managing cloud infrastructure.", "experience_years": 5, "education": "B.E. in Information Technology, Pune University", "location": "Bangalore, India", "date_joined": "2021-02-10", "skills": [ { "name": "Docker", "level": "advanced", "category": "DevOps", "years_experience": 4 }, { "name": "Kubernetes", "level": "intermediate", "category": "DevOps", "years_experience": 3 }, { "name": "AWS", "level": "advanced", "category": "Cloud", "years_experience": 4 }, { "name": "CI/CD", "level": "advanced", "category": "DevOps", "years_experience": 5 }, { "name": "Jenkins", "level": "intermediate", "category": "DevOps", "years_experience": 3 } ], "goals": [ { "title": "AWS DevOps Engineer Professional", "goal_type": "certification", "priority": "medium", "timeframe": "1 year", "description": "Obtain AWS DevOps Engineer Professional certification" } ], "roles": [ { "id": "role_devops_mid", "title": "DevOps Engineer", "department": "DevOps & Cloud", "level": "Mid" } ], "certifications": [ { "id": "cert_aws_solutions", "name": "AWS Solutions Architect", "issuing_organization": "Amazon Web Services", "date_obtained": "2022-05-15", "valid_until": "2025-05-15" } ], "department": "DevOps & Cloud" },
        { "id": "p_anjali", "type": "Person", "name": "Anjali Reddy", "email": "anjali.reddy@aureliatech.com", "phone": "+91-9876543213", "headline": "Senior QA Engineer", "summary": "Quality assurance engineer with 6 years of experience in manual and automated testing for web and mobile applications.", "experience_years": 6, "education": "M.Sc. in Computer Science, Hyderabad University", "location": "Bangalore, India", "date_joined": "2020-09-05", "skills": [ { "name": "Selenium", "level": "advanced", "category": "Testing", "years_experience": 5 }, { "name": "Manual Testing", "level": "expert", "category": "Testing", "years_experience": 6 }, { "name": "Test Planning", "level": "advanced", "category": "Testing", "years_experience": 5 }, { "name": "JIRA", "level": "intermediate", "category": "Tools", "years_experience": 4 }, { "name": "API Testing", "level": "intermediate", "category": "Testing", "years_experience": 3 } ], "goals": [ { "title": "Lead QA Team", "goal_type": "career", "priority": "medium", "timeframe": "2 years", "description": "Lead the QA department and implement advanced testing strategies" } ], "roles": [ { "id": "role_qa_senior", "title": "Senior QA Engineer", "department": "Quality Assurance", "level": "Senior" } ], "certifications": [ { "id": "cert_istqb", "name": "ISTQB Certified Tester", "issuing_organization": "ISTQB", "date_obtained": "2021-03-15", "valid_until": "2024-03-15" } ], "department": "Quality Assurance" },
        { "id": "p_vikram", "type": "Person", "name": "Vikram Singh", "email": "vikram.singh@aureliatech.com", "phone": "+91-9876543214", "headline": "Senior Project Manager", "summary": "Project manager with 10 years of experience in managing software development projects using Agile methodologies.", "experience_years": 10, "education": "MBA in IT Management, IIM Bangalore", "location": "Bangalore, India", "date_joined": "2018-11-20", "skills": [ { "name": "Agile", "level": "expert", "category": "Methodology", "years_experience": 8 }, { "name": "Scrum", "level": "expert", "category": "Methodology", "years_experience": 8 }, { "name": "JIRA", "level": "advanced", "category": "Tools", "years_experience": 7 }, { "name": "Risk Management", "level": "advanced", "category": "Management", "years_experience": 6 }, { "name": "Stakeholder Management", "level": "expert", "category": "Management", "years_experience": 9 } ], "goals": [ { "title": "Program Manager", "goal_type": "career", "priority": "high", "timeframe": "2 years", "description": "Manage multiple related projects as a program" } ], "roles": [ { "id": "role_pm_senior", "title": "Senior Project Manager", "department": "Project Management", "level": "Senior" } ], "certifications": [ { "id": "cert_pmp", "name": "Project Management Professional", "issuing_organization": "PMI", "date_obtained": "2021-11-10", "valid_until": "2024-11-10" }, { "id": "cert_csm", "name": "Certified ScrumMaster", "issuing_organization": "Scrum Alliance", "date_obtained": "2022-02-28", "valid_until": "2024-02-28" } ], "department": "Project Management" },
        { "id": "p_kavita", "type": "Person", "name": "Kavita Deshmukh", "email": "kavita.deshmukh@aureliatech.com", "phone": "+91-9876543215", "headline": "Mid-Level AI Engineer", "summary": "AI engineer with 4 years of experience in natural language processing and computer vision applications.", "experience_years": 4, "education": "M.Tech in AI, IIT Madras", "location": "Bangalore, India", "date_joined": "2022-01-10", "skills": [ { "name": "Python", "level": "advanced", "category": "Programming", "years_experience": 5 }, { "name": "TensorFlow", "level": "intermediate", "category": "AI Framework", "years_experience": 3 }, { "name": "NLP", "level": "advanced", "category": "AI", "years_experience": 4 }, { "name": "Computer Vision", "level": "intermediate", "category": "AI", "years_experience": 2 }, { "name": "PyTorch", "level": "intermediate", "category": "AI Framework", "years_experience": 2 } ], "goals": [ { "title": "Specialize in NLP", "goal_type": "technical", "priority": "high", "timeframe": "1 year", "description": "Become subject matter expert in natural language processing" } ], "roles": [ { "id": "role_ai_mid", "title": "Mid-Level AI Engineer", "department": "AI & Machine Learning", "level": "Mid" } ], "certifications": [ { "id": "cert_nlp", "name": "Natural Language Processing Specialization", "issuing_organization": "Coursera", "date_obtained": "2022-06-15", "valid_until": "2025-06-15" } ], "department": "AI & Machine Learning" },
        { "id": "p_rahul", "type": "Person", "name": "Rahul Verma", "email": "rahul.verma@aureliatech.com", "phone": "+91-9876543216", "headline": "Mid-Level Full Stack Developer", "summary": "Full stack developer with 5 years of experience in building web applications using React and Node.js.", "experience_years": 5, "education": "B.Tech in Computer Science, IIIT Hyderabad", "location": "Bangalore, India", "date_joined": "2021-05-15", "skills": [ { "name": "React", "level": "advanced", "category": "Frontend", "years_experience": 4 }, { "name": "Node.js", "level": "advanced", "category": "Backend", "years_experience": 4 }, { "name": "MongoDB", "level": "intermediate", "category": "Database", "years_experience": 3 }, { "name": "GraphQL", "level": "intermediate", "category": "Backend", "years_experience": 2 }, { "name": "Next.js", "level": "intermediate", "category": "Frontend", "years_experience": 2 } ], "goals": [ { "title": "Become React Expert", "goal_type": "technical", "priority": "medium", "timeframe": "1 year", "description": "Deepen knowledge in React ecosystem and advanced patterns" } ], "roles": [ { "id": "role_fs_mid", "title": "Mid-Level Full Stack Developer", "department": "Full Stack Development", "level": "Mid" } ], "certifications": [ { "id": "cert_react", "name": "React Developer Certification", "issuing_organization": "Meta", "date_obtained": "2022-09-10", "valid_until": "2024-09-10" } ], "department": "Full Stack Development" },
        { "id": "p_neha", "type": "Person", "name": "Neha Gupta", "email": "neha.gupta@aureliatech.com", "phone": "+91-9876543217", "headline": "Junior QA Engineer", "summary": "Quality assurance engineer with 2 years of experience in manual testing and test automation.", "experience_years": 2, "education": "B.E. in Computer Science, VTU Belgaum", "location": "Bangalore, India", "date_joined": "2022-07-20", "skills": [ { "name": "Manual Testing", "level": "advanced", "category": "Testing", "years_experience": 2 }, { "name": "Selenium", "level": "basic", "category": "Testing", "years_experience": 1 }, { "name": "Test Case Design", "level": "intermediate", "category": "Testing", "years_experience": 2 }, { "name": "Bug Tracking", "level": "intermediate", "category": "Testing", "years_experience": 2 }, { "name": "API Testing", "level": "basic", "category": "Testing", "years_experience": 1 } ], "goals": [ { "title": "Learn Automation Testing", "goal_type": "technical", "priority": "high", "timeframe": "6 months", "description": "Master test automation frameworks and tools" } ], "roles": [ { "id": "role_qa_junior", "title": "Junior QA Engineer", "department": "Quality Assurance", "level": "Junior" } ], "certifications": [], "department": "Quality Assurance" },
        { "id": "p_arjun", "type": "Person", "name": "Arjun Nair", "email": "arjun.nair@aureliatech.com", "phone": "+91-9876543218", "headline": "Junior Full Stack Developer", "summary": "Full stack developer with 3 years of experience in web development using JavaScript technologies.", "experience_years": 3, "education": "B.Tech in Information Technology, Cochin University", "location": "Bangalore, India", "date_joined": "2022-03-10", "skills": [ { "name": "React", "level": "intermediate", "category": "Frontend", "years_experience": 2 }, { "name": "Node.js", "level": "intermediate", "category": "Backend", "years_experience": 2 }, { "name": "JavaScript", "level": "advanced", "category": "Programming", "years_experience": 3 }, { "name": "HTML/CSS", "level": "advanced", "category": "Frontend", "years_experience": 3 }, { "name": "MySQL", "level": "intermediate", "category": "Database", "years_experience": 2 } ], "goals": [ { "title": "Full Stack Mastery", "goal_type": "technical", "priority": "high", "timeframe": "2 years", "description": "Become proficient in all aspects of full stack development" } ], "roles": [ { "id": "role_fs_junior", "title": "Junior Full Stack Developer", "department": "Full Stack Development", "level": "Junior" } ], "certifications": [], "department": "Full Stack Development" },
        { "id": "p_sneha", "type": "Person", "name": "Sneha Kapoor", "email": "sneha.kapoor@aureliatech.com", "phone": "+91-9876543219", "headline": "Junior AI Engineer", "summary": "AI engineer with 2 years of experience in machine learning and data analysis.", "experience_years": 2, "education": "M.Sc. in Data Science, Bangalore University", "location": "Bangalore, India", "date_joined": "2022-11-15", "skills": [ { "name": "Python", "level": "intermediate", "category": "Programming", "years_experience": 3 }, { "name": "Machine Learning", "level": "intermediate", "category": "AI", "years_experience": 2 }, { "name": "Data Analysis", "level": "advanced", "category": "Data Science", "years_experience": 3 }, { "name": "Pandas", "level": "advanced", "category": "Data Science", "years_experience": 3 }, { "name": "Scikit-learn", "level": "intermediate", "category": "AI", "years_experience": 2 } ], "goals": [ { "title": "Deep Learning Specialization", "goal_type": "technical", "priority": "medium", "timeframe": "1 year", "description": "Complete deep learning specialization and apply to projects" } ], "roles": [ { "id": "role_ai_junior", "title": "Junior AI Engineer", "department": "AI & Machine Learning", "level": "Junior" } ], "certifications": [ { "id": "cert_data_science", "name": "Data Science Professional Certificate", "issuing_organization": "IBM", "date_obtained": "2022-08-20", "valid_until": "2025-08-20" } ], "department": "AI & Machine Learning" }
      ],
      "relationships": [
        { "from": "p_rajesh", "to": "dept_ai", "type": "BELONGS_TO" },
        { "from": "p_rajesh", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_rajesh", "to": "role_ai_senior", "type": "HAS_ROLE" },
        { "from": "p_rajesh", "to": "proj_fintech_ai", "type": "WORKS_ON" },
        { "from": "p_rajesh", "to": "team_fintech", "type": "MEMBER_OF" },
        { "from": "p_rajesh", "to": "cert_tensorflow_dev", "type": "HAS_CERTIFICATION" },
        { "from": "p_priya", "to": "dept_fullstack", "type": "BELONGS_TO" },
        { "from": "p_priya", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_priya", "to": "role_fs_senior", "type": "HAS_ROLE" },
        { "from": "p_priya", "to": "proj_healthcare_app", "type": "WORKS_ON" },
        { "from": "p_priya", "to": "team_healthcare", "type": "MEMBER_OF" },
        { "from": "p_amit", "to": "dept_devops", "type": "BELONGS_TO" },
        { "from": "p_amit", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_amit", "to": "role_devops_mid", "type": "HAS_ROLE" },
        { "from": "p_amit", "to": "proj_healthcare_app", "type": "WORKS_ON" },
        { "from": "p_amit", "to": "team_healthcare", "type": "MEMBER_OF" },
        { "from": "p_amit", "to": "cert_aws_solutions", "type": "HAS_CERTIFICATION" },
        { "from": "p_anjali", "to": "dept_qa", "type": "BELONGS_TO" },
        { "from": "p_anjali", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_anjali", "to": "role_qa_senior", "type": "HAS_ROLE" },
        { "from": "p_anjali", "to": "proj_healthcare_app", "type": "WORKS_ON" },
        { "from": "p_anjali", "to": "team_healthcare", "type": "MEMBER_OF" },
        { "from": "p_vikram", "to": "dept_pm", "type": "BELONGS_TO" },
        { "from": "p_vikram", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_vikram", "to": "role_pm_senior", "type": "HAS_ROLE" },
        { "from": "p_vikram", "to": "proj_fintech_ai", "type": "LEADS" },
        { "from": "p_vikram", "to": "proj_healthcare_app", "type": "WORKS_ON" },
        { "from": "p_vikram", "to": "team_fintech", "type": "MEMBER_OF" },
        { "from": "p_vikram", "to": "cert_pmp", "type": "HAS_CERTIFICATION" },
        { "from": "p_vikram", "to": "cert_csm", "type": "HAS_CERTIFICATION" },
        { "from": "p_kavita", "to": "dept_ai", "type": "BELONGS_TO" },
        { "from": "p_kavita", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_kavita", "to": "role_ai_mid", "type": "HAS_ROLE" },
        { "from": "p_kavita", "to": "proj_fintech_ai", "type": "WORKS_ON" },
        { "from": "p_kavita", "to": "team_fintech", "type": "MEMBER_OF" },
        { "from": "p_kavita", "to": "cert_nlp", "type": "HAS_CERTIFICATION" },
        { "from": "p_rahul", "to": "dept_fullstack", "type": "BELONGS_TO" },
        { "from": "p_rahul", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_rahul", "to": "role_fs_mid", "type": "HAS_ROLE" },
        { "from": "p_rahul", "to": "proj_healthcare_app", "type": "WORKS_ON" },
        { "from": "p_rahul", "to": "team_healthcare", "type": "MEMBER_OF" },
        { "from": "p_rahul", "to": "cert_react", "type": "HAS_CERTIFICATION" },
        { "from": "p_neha", "to": "dept_qa", "type": "BELONGS_TO" },
        { "from": "p_neha", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_neha", "to": "role_qa_junior", "type": "HAS_ROLE" },
        { "from": "p_neha", "to": "proj_healthcare_app", "type": "WORKS_ON" },
        { "from": "p_neha", "to": "team_healthcare", "type": "MEMBER_OF" },
        { "from": "p_arjun", "to": "dept_fullstack", "type": "BELONGS_TO" },
        { "from": "p_arjun", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_arjun", "to": "role_fs_junior", "type": "HAS_ROLE" },
        { "from": "p_arjun", "to": "proj_retail_analytics", "type": "WORKS_ON" },
        { "from": "p_arjun", "to": "team_retail", "type": "MEMBER_OF" },
        { "from": "p_sneha", "to": "dept_ai", "type": "BELONGS_TO" },
        { "from": "p_sneha", "to": "aurelia_tech", "type": "EMPLOYED_BY" },
        { "from": "p_sneha", "to": "role_ai_junior", "type": "HAS_ROLE" },
        { "from": "p_sneha", "to": "proj_fintech_ai", "type": "WORKS_ON" },
        { "from": "p_sneha", "to": "team_fintech", "type": "MEMBER_OF" },
        { "from": "p_sneha", "to": "cert_data_science", "type": "HAS_CERTIFICATION" },
        { "from": "dept_ai", "to": "aurelia_tech", "type": "WORKS_IN" },
        { "from": "dept_fullstack", "to": "aurelia_tech", "type": "WORKS_IN" },
        { "from": "dept_devops", "to": "aurelia_tech", "type": "WORKS_IN" },
        { "from": "dept_qa", "to": "aurelia_tech", "type": "WORKS_IN" },
        { "from": "dept_pm", "to": "aurelia_tech", "type": "WORKS_IN" },
        { "from": "proj_fintech_ai", "to": "team_fintech", "type": "ASSIGNED_TO" },
        { "from": "proj_healthcare_app", "to": "team_healthcare", "type": "ASSIGNED_TO" },
        { "from": "proj_retail_analytics", "to": "team_retail", "type": "ASSIGNED_TO" },
        { "from": "client_fintech", "to": "proj_fintech_ai", "type": "CLIENT_OF" },
        { "from": "client_healthcare", "to": "proj_healthcare_app", "type": "CLIENT_OF" },
        { "from": "client_retail", "to": "proj_retail_analytics", "type": "CLIENT_OF" },
        { "from": "client_edtech", "to": "proj_edtech_platform", "type": "CLIENT_OF" },
        { "from": "proj_fintech_ai", "to": "tech_python", "type": "USES_TECHNOLOGY" },
        { "from": "proj_fintech_ai", "to": "tech_tensorflow", "type": "USES_TECHNOLOGY" },
        { "from": "proj_fintech_ai", "to": "tech_aws", "type": "USES_TECHNOLOGY" },
        { "from": "proj_healthcare_app", "to": "tech_react", "type": "USES_TECHNOLOGY" },
        { "from": "proj_healthcare_app", "to": "tech_nodejs", "type": "USES_TECHNOLOGY" },
        { "from": "proj_healthcare_app", "to": "tech_mongodb", "type": "USES_TECHNOLOGY" },
        { "from": "proj_retail_analytics", "to": "tech_react", "type": "USES_TECHNOLOGY" },
        { "from": "proj_retail_analytics", "to": "tech_python", "type": "USES_TECHNOLOGY" },
        { "from": "proj_retail_analytics", "to": "tech_aws", "type": "USES_TECHNOLOGY" },
        { "from": "proj_edtech_platform", "to": "tech_react", "type": "USES_TECHNOLOGY" },
        { "from": "proj_edtech_platform", "to": "tech_nodejs", "type": "USES_TECHNOLOGY" },
        { "from": "proj_edtech_platform", "to": "tech_docker", "type": "USES_TECHNOLOGY" },
        { "from": "p_rajesh", "to": "p_vikram", "type": "REPORTS_TO" },
        { "from": "p_priya", "to": "p_vikram", "type": "REPORTS_TO" },
        { "from": "p_amit", "to": "p_vikram", "type": "REPORTS_TO" },
        { "from": "p_anjali", "to": "p_vikram", "type": "REPORTS_TO" },
        { "from": "p_kavita", "to": "p_rajesh", "type": "REPORTS_TO" },
        { "from": "p_sneha", "to": "p_rajesh", "type": "REPORTS_TO" },
        { "from": "p_rahul", "to": "p_priya", "type": "REPORTS_TO" },
        { "from": "p_arjun", "to": "p_priya", "type": "REPORTS_TO" },
        { "from": "p_neha", "to": "p_anjali", "type": "REPORTS_TO" }
      ]
    }

    # 3. Write Files
    print("Generating output files...")
    
    with open("ontology.schema.json", "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)
    print(f"Created: {os.path.abspath('ontology.schema.json')}")

    with open("synthetic_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Created: {os.path.abspath('synthetic_data.json')}")

if __name__ == "__main__":
    main()
