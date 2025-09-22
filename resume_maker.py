import json
from openai import OpenAI
from dotenv import load_dotenv
import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

# Load API Key
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ---------------- Function: Generate Resume ---------------- #
def generate_resume(name, email, phone, education, skills, experience, template="professional"):
    """
    Generates a formatted resume and saves it as a PDF file.
    Auto-generates summary using GPT.
    """
    try:
        # -------- Auto-generate summary with GPT -------- #
        summary_prompt = f"""
        Generate a professional 3-4 line summary for a resume.
        Details:
        Education: {education}
        Skills: {skills}
        Experience: {experience}
        """
        summary_resp = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": summary_prompt}]
        )
        summary = summary_resp.choices[0].message.content.strip()

        # -------- Create PDF -------- #
        file_name = f"{name.replace(' ', '_')}_Resume.pdf"
        doc = SimpleDocTemplate(file_name, pagesize=letter)
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(name="TitleStyle", parent=styles['Title'], alignment=TA_CENTER, fontSize=18, spaceAfter=12)
        heading_style = ParagraphStyle(name="HeadingStyle", parent=styles['Heading2'], spaceBefore=12, textColor="darkblue")
        normal_style = styles['Normal']

        story = []

        # Title
        story.append(Paragraph(f"{name}", title_style))
        story.append(Paragraph(f"Email: {email} | Phone: {phone}", normal_style))
        story.append(Spacer(1, 12))

        # Summary
        story.append(Paragraph("<b>💡 Summary</b>", heading_style))
        story.append(Paragraph(summary, normal_style))
        story.append(Spacer(1, 12))

        # Education
        story.append(Paragraph("<b>🎓 Education</b>", heading_style))
        edu_points = [ListItem(Paragraph(item.strip(), normal_style)) for item in education.split(";")]
        story.append(ListFlowable(edu_points, bulletType="bullet"))
        story.append(Spacer(1, 12))

        # Experience
        story.append(Paragraph("<b>💼 Experience</b>", heading_style))
        exp_points = [ListItem(Paragraph(item.strip(), normal_style)) for item in experience.split(";")]
        story.append(ListFlowable(exp_points, bulletType="bullet"))
        story.append(Spacer(1, 12))

        # Skills
        story.append(Paragraph("<b>🛠 Skills</b>", heading_style))
        skill_points = [ListItem(Paragraph(skill.strip(), normal_style)) for skill in skills.split(",")]
        story.append(ListFlowable(skill_points, bulletType="bullet"))
        story.append(Spacer(1, 12))

        doc.build(story)

        return f"✅ Resume generated successfully and saved as {file_name}"
    except Exception as e:
        return f"Error generating resume: {e}"


# ---------------- GPT Function Definitions ---------------- #
functions = [
    {
        "name": "generate_resume",
        "description": "Generate a formatted resume with auto-summary and PDF export.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Full name of the person"},
                "email": {"type": "string", "description": "Email address"},
                "phone": {"type": "string", "description": "Phone number"},
                "education": {"type": "string", "description": "Education details separated by ';' for points"},
                "skills": {"type": "string", "description": "Comma-separated list of skills"},
                "experience": {"type": "string", "description": "Work experience separated by ';' for points"},
                "template": {"type": "string", "enum": ["professional", "modern", "minimal"], "description": "Resume template style"},
            },
            "required": ["name", "email", "phone", "education", "skills", "experience"],
        },
    }
]


# ---------------- Chat Loop ---------------- #
messages = []
print("📄 Resume Maker Chatbot with Auto-Summary (type 'exit' to quit) 📄")

while True:
    user_input = input("\nYou: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Goodbye! 👋")
        break

    messages.append({"role": "user", "content": user_input})
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        functions=functions,
        function_call="auto",
    )

    message = response.choices[0].message

    if message.function_call:
        func_name = message.function_call.name
        func_args = json.loads(message.function_call.arguments)

        # Call resume function
        result = generate_resume(
            func_args.get("name"),
            func_args.get("email"),
            func_args.get("phone"),
            func_args.get("education"),
            func_args.get("skills"),
            func_args.get("experience"),
            func_args.get("template", "professional"),
        )

        messages.append(message)
        messages.append({
            "role": "function",
            "name": func_name,
            "content": result,
        })

        follow_up = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
        )
        final_reply = follow_up.choices[0].message.content
        print("\nBot:\n", final_reply)
        messages.append({"role": "assistant", "content": final_reply})

    else:
        print("Bot:", message.content)
        messages.append({"role": "assistant", "content": message.content})
