import re
from typing import List

# Comprehensive Skill Taxonomy
KNOWN_SKILLS = [
    # Languages
    "Python", "Java", "C++", "C#", "C", "JavaScript", "TypeScript", "Go", "Golang", "Rust", 
    "PHP", "Ruby", "Swift", "Kotlin", "R", "Scala", "SQL", "HTML", "CSS", "HTML5", "CSS3",
    
    # Backend & Web Frameworks
    "FastAPI", "Django", "Flask", "Spring", "Spring Boot", "Express", "Node.js", "Node",
    "NestJS", "Laravel", "ASP.NET", "Ruby on Rails", "REST API", "GraphQL", "gRPC", "Microservices",
    
    # Frontend
    "React", "React.js", "Vue", "Vue.js", "Angular", "Next.js", "Nuxt.js", "Redux", "Bootstrap",
    "Tailwind", "TailwindCSS", "jQuery", "WebAssembly",
    
    # Databases & Caching
    "PostgreSQL", "Postgres", "MySQL", "SQLite", "MongoDB", "Redis", "Elasticsearch",
    "Cassandra", "DynamoDB", "MariaDB", "Oracle", "SQLServer", "Firebase",
    
    # DevOps, Cloud & Tools
    "Docker", "Kubernetes", "AWS", "Amazon Web Services", "Azure", "GCP", "Google Cloud",
    "Git", "GitHub", "GitLab", "CI/CD", "Terraform", "Ansible", "Jenkins", "Linux", "Bash",
    "Nginx", "Apache",
    
    # Data Science, AI & ML
    "TensorFlow", "PyTorch", "Keras", "Scikit-Learn", "Sklearn", "Pandas", "NumPy",
    "SciPy", "OpenCV", "SpaCy", "NLTK", "Transformers", "Sentence Transformers",
    "NLP", "Computer Vision", "Machine Learning", "Deep Learning", "LLMs", "LangChain"
]

def extract_skills(text: str) -> List[str]:
    """
    Extracts skills from text based on predefined taxonomy using regex boundaries.
    Normalizes skill names to avoid duplicates.
    """
    if not text:
        return []

    found_skills = set()
    text_lower = text.lower()

    for skill in KNOWN_SKILLS:
        # Escaping special regex characters like C++, C#, .js, etc.
        escaped_skill = re.escape(skill)
        
        # Word boundary condition, taking care of special chars like C++
        if re.search(rf'(?<!\w){escaped_skill}(?!\w)', text, re.IGNORECASE):
            # Standardize common variations
            std_skill = skill
            if skill.lower() in ["react.js", "react"]: std_skill = "React"
            elif skill.lower() in ["vue.js", "vue"]: std_skill = "Vue.js"
            elif skill.lower() in ["node.js", "node"]: std_skill = "Node.js"
            elif skill.lower() in ["postgres", "postgresql"]: std_skill = "PostgreSQL"
            elif skill.lower() in ["sklearn", "scikit-learn"]: std_skill = "Scikit-Learn"
            elif skill.lower() in ["golang", "go"]: std_skill = "Go"
            elif skill.lower() in ["html5", "html"]: std_skill = "HTML"
            elif skill.lower() in ["css3", "css"]: std_skill = "CSS"
            
            found_skills.add(std_skill)

    return sorted(list(found_skills))
