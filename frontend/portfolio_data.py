"""Static portfolio metadata matching Adnan Sarwar's resume PDF."""

CANDIDATE = {
    "name": "Adnan Sarwar",
    "initials": "AS",
    "headline": "Full-Stack & GenAI Developer",
    "subheadline": "B.Tech CSE (2023–2027) • MERN Stack • Java & DSA (200+ Problems)",
    "location": "Howrah, West Bengal, India",
    "availability": "Open to SDE / Full-Stack Roles & Internships",
    "email": "adnansarwar3214@gamil.com",
    "phone": "+91 8420681033",
    "linkedin": "https://www.linkedin.com/in/adnan-sarwar-409522364",
    "github": "https://github.com/adnansarwar04",
    "summary": (
        "Computer Science and Engineering student with a strong foundation in Java, "
        "Data Structures & Algorithms, OOP, and full-stack web development. Hands-on "
        "experience building AI-powered MERN applications, RESTful APIs, and responsive UIs."
    ),
    "highlights": [
        {"label": "Coding Problems", "value": "200+", "detail": "DSA & Problem Solving"},
        {"label": "B.Tech CGPA", "value": "7.82", "detail": "Out of 10.0 (CSE)"},
        {"label": "API Latency", "value": "<300ms", "detail": "REST CRUD benchmark"},
        {"label": "Time Saved", "value": "70%", "detail": "AI Resume Generation"},
    ],
    "skills": [
        {"category": "Languages", "items": ["Java", "JavaScript", "C", "SQL"]},
        {"category": "Frontend", "items": ["React.js", "Tailwind CSS", "HTML5", "CSS3", "Bootstrap"]},
        {
            "category": "Backend & AI",
            "items": ["Node.js", "Express.js", "REST APIs", "OpenAI API", "Gemini AI", "Google Maps API"],
        },
        {"category": "Databases & Tools", "items": ["MongoDB", "MySQL", "Git", "GitHub", "Postman", "VS Code"]},
        {"category": "Core CS", "items": ["DSA", "OOP", "DBMS", "Operating Systems", "Computer Networks"]},
    ],
    "projects": [
        {
            "id": "ai-seo-analyser",
            "title": "AI SEO Analyser",
            "period": "May 2026 – Ongoing",
            "badge": "GenAI + Automation",
            "stack": ["React.js", "Node.js", "Express.js", "MongoDB", "Gemini AI", "Browserbase"],
            "impact": "Automated SEO auditing, keyword rank tracking, and AI-generated optimization reports.",
            "prompt": (
                "Walk me through Adnan's AI SEO Analyser project—architecture, tech stack, "
                "and technical challenges solved."
            ),
        },
        {
            "id": "ai-resume-builder",
            "title": "AI Resume Builder",
            "period": "Aug 2025 – Nov 2025",
            "badge": "Full-Stack MERN + AI",
            "stack": ["React.js", "Node.js", "Express.js", "MongoDB", "OpenAI/Gemini API", "Tailwind CSS", "JWT"],
            "impact": "Reduced resume creation time by up to 70% with sub-300ms API response times.",
            "prompt": (
                "Tell me about Adnan's AI Resume Builder project and how he achieved the 70% "
                "time reduction and sub-300ms API latency."
            ),
        },
    ],
    "education": [
        {
            "degree": "B.Tech in Computer Science",
            "institution": "ST. Thomas' College of Engineering & Technology, Kolkata",
            "period": "2023 – 2027",
            "score": "CGPA: 7.82 / 10.0",
        },
        {
            "degree": "Higher Secondary (WBCHSE)",
            "institution": "Shree Jain Vidyalaya For Boys",
            "period": "2020 – 2022",
            "score": "73.4%",
        },
        {
            "degree": "Secondary (WBBSE)",
            "institution": "Shree Jain Vidyalaya For Boys",
            "period": "2018 – 2020",
            "score": "61.14%",
        },
    ],
    "certifications": [
        {"title": "Java Essentials (EDU)", "issuer": "Infosys Springboard", "date": "Jan 31, 2026"},
        {
            "title": "GenAI-Powered Data Analytics Job Simulation",
            "issuer": "Tata Forge",
            "date": "Jul 3, 2025",
        },
        {"title": "Technology Job Simulation", "issuer": "Deloitte", "date": "Jun 28, 2025"},
    ],
}

VISITOR_ROLES = [
    "HR / Recruiter",
    "Tech Lead / Engineer",
    "Startup Founder",
]

STARTER_PROMPTS = [
    {
        "title": "30-Second Elevator Pitch",
        "subtitle": "Why Adnan stands out as a candidate",
        "prompt": (
            "Give me a concise 30-second elevator pitch for Adnan Sarwar as a "
            "Software Engineer / Full-Stack candidate."
        ),
    },
    {
        "title": "GenAI & MERN Projects",
        "subtitle": "AI SEO Analyser & AI Resume Builder",
        "prompt": (
            "Explain Adnan's two main AI projects and the measurable impact or "
            "engineering highlights behind them."
        ),
    },
    {
        "title": "Technical Stack & CS Core",
        "subtitle": "Java, React, Node.js, MongoDB & DSA",
        "prompt": (
            "What is Adnan's complete technical stack, database experience, and "
            "core Computer Science foundation?"
        ),
    },
    {
        "title": "Education & Contact Info",
        "subtitle": "B.Tech CGPA, certifications & reach-out",
        "prompt": (
            "Summarize Adnan's education, certifications, and how an HR team can "
            "reach out to schedule an interview."
        ),
    },
]

FOLLOW_UP_SUGGESTIONS = [
    "What are Adnan's strongest backend & API skills?",
    "How does Adnan use Generative AI in real apps?",
    "Summarize his B.Tech education and certifications.",
    "How can I contact Adnan for an interview?",
]

SAMPLE_JDS = {
    "Full-Stack Developer Intern": (
        "Looking for a Full-Stack Intern proficient in React.js, Node.js, Express.js, "
        "MongoDB/SQL, REST APIs, and Git. Experience integrating LLM APIs (OpenAI/Gemini) "
        "and strong DSA fundamentals is a big plus."
    ),
    "Junior SDE (Java + Web)": (
        "Seeking a Software Development Engineer with strong Java, OOP, Data Structures & "
        "Algorithms, SQL/DBMS knowledge, and experience building scalable web applications."
    ),
}
