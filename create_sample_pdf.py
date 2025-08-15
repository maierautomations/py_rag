#!/usr/bin/env python3
"""
Create a sample PDF document for testing the RAG system's PDF ingestion.

This script creates a PDF with information about Python programming
to test the PDF reading functionality.
"""

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.enums import TA_JUSTIFY
    print("✅ Using reportlab for PDF generation")
except ImportError:
    print("❌ reportlab not installed. Installing fallback method...")
    print("Run: pip install reportlab")
    print("\nCreating a simple text file instead that you can convert to PDF...")
    
    # Fallback: Create text content that can be converted to PDF
    content = """
PYTHON PROGRAMMING GUIDE
========================

Chapter 1: Introduction to Python
----------------------------------

Python is a high-level, interpreted programming language that has gained immense popularity 
due to its simplicity, readability, and versatility. Created by Guido van Rossum and first 
released in 1991, Python has evolved to become one of the most widely used programming 
languages in the world.

Key Characteristics:
- Interpreted Language: Python code is executed line by line
- Dynamically Typed: Variable types are determined at runtime
- Object-Oriented: Supports OOP principles
- High-Level: Abstracts away low-level details
- Cross-Platform: Runs on Windows, macOS, Linux, and more

Chapter 2: Python Applications
-------------------------------

Python is used across various domains:

1. Web Development
   - Django and Flask frameworks
   - RESTful APIs and microservices
   - Full-stack web applications

2. Data Science and Analytics
   - NumPy for numerical computing
   - Pandas for data manipulation
   - Matplotlib and Seaborn for visualization
   - Jupyter notebooks for interactive analysis

3. Machine Learning and AI
   - TensorFlow and PyTorch for deep learning
   - Scikit-learn for traditional ML
   - Natural Language Processing with NLTK and spaCy

4. Automation and Scripting
   - System administration tasks
   - File manipulation and processing
   - Web scraping with Beautiful Soup and Scrapy

Chapter 3: Python Best Practices
---------------------------------

Writing Clean Code:
1. Follow PEP 8 style guidelines
2. Use meaningful variable and function names
3. Write comprehensive docstrings
4. Keep functions small and focused
5. Use type hints for better code clarity

Testing and Debugging:
- Write unit tests with pytest or unittest
- Use debugging tools like pdb
- Implement logging for production code
- Handle exceptions gracefully

Performance Optimization:
- Profile code to identify bottlenecks
- Use appropriate data structures
- Consider using NumPy for numerical operations
- Leverage multiprocessing for CPU-bound tasks
- Use async/await for I/O-bound operations

Chapter 4: Advanced Python Concepts
------------------------------------

Decorators:
Decorators are a powerful feature that allows you to modify or enhance functions and 
classes. They provide a clean syntax for wrapping functions with additional functionality.

Generators:
Generators are memory-efficient ways to work with large datasets. They yield values 
one at a time instead of storing entire sequences in memory.

Context Managers:
Context managers ensure proper resource management using the 'with' statement. They 
guarantee that cleanup code runs even if an error occurs.

Metaclasses:
Metaclasses are classes whose instances are classes themselves. They allow you to 
customize class creation and behavior.

Chapter 5: Python Ecosystem
---------------------------

Package Management:
- pip: The standard package installer
- virtualenv/venv: Create isolated Python environments
- Poetry: Modern dependency management
- Conda: Package manager for data science

Popular IDEs and Editors:
- PyCharm: Full-featured Python IDE
- Visual Studio Code: Lightweight, extensible editor
- Jupyter: Interactive notebooks for data science
- Vim/Emacs: Terminal-based editors with Python support

Community Resources:
- Python.org: Official documentation
- PyPI: Python Package Index
- Stack Overflow: Q&A platform
- GitHub: Open-source projects
- PyCon: Python conferences worldwide

Conclusion
----------

Python's combination of simplicity, power, and versatility makes it an excellent choice 
for beginners and experts alike. Its extensive ecosystem, strong community support, and 
wide range of applications ensure that Python will continue to be a dominant force in 
the programming world for years to come.

Whether you're building web applications, analyzing data, creating machine learning 
models, or automating tasks, Python provides the tools and libraries you need to 
succeed. The key to mastering Python is consistent practice, exploring its vast 
ecosystem, and engaging with the vibrant Python community.
"""
    
    with open("sample_python_guide.txt", "w") as f:
        f.write(content)
    
    print("✅ Created sample_python_guide.txt")
    print("📝 Please convert this to PDF using any online converter or word processor")
    exit()

# Create PDF using reportlab
def create_sample_pdf():
    """Create a sample PDF document about Python programming."""
    
    # Create the PDF file
    pdf_filename = "sample_python_guide.pdf"
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='Justify',
        parent=styles['Normal'],
        alignment=TA_JUSTIFY,
        fontSize=11,
        leading=14
    ))
    
    # Title
    title = Paragraph("<font size=20><b>Python Programming Guide</b></font>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    # Chapter 1
    chapter1_title = Paragraph("<font size=14><b>Chapter 1: Introduction to Python</b></font>", styles['Heading1'])
    elements.append(chapter1_title)
    elements.append(Spacer(1, 12))
    
    intro_text = """
    Python is a high-level, interpreted programming language that has gained immense popularity 
    due to its simplicity, readability, and versatility. Created by Guido van Rossum and first 
    released in 1991, Python has evolved to become one of the most widely used programming 
    languages in the world.
    """
    elements.append(Paragraph(intro_text, styles['Justify']))
    elements.append(Spacer(1, 12))
    
    characteristics = """
    <b>Key Characteristics:</b><br/>
    • Interpreted Language: Python code is executed line by line<br/>
    • Dynamically Typed: Variable types are determined at runtime<br/>
    • Object-Oriented: Supports OOP principles<br/>
    • High-Level: Abstracts away low-level details<br/>
    • Cross-Platform: Runs on Windows, macOS, Linux, and more
    """
    elements.append(Paragraph(characteristics, styles['Normal']))
    elements.append(Spacer(1, 12))
    
    # Chapter 2
    chapter2_title = Paragraph("<font size=14><b>Chapter 2: Python Applications</b></font>", styles['Heading1'])
    elements.append(chapter2_title)
    elements.append(Spacer(1, 12))
    
    applications = """
    Python is used across various domains:<br/><br/>
    
    <b>1. Web Development</b><br/>
    • Django and Flask frameworks<br/>
    • RESTful APIs and microservices<br/>
    • Full-stack web applications<br/><br/>
    
    <b>2. Data Science and Analytics</b><br/>
    • NumPy for numerical computing<br/>
    • Pandas for data manipulation<br/>
    • Matplotlib and Seaborn for visualization<br/>
    • Jupyter notebooks for interactive analysis<br/><br/>
    
    <b>3. Machine Learning and AI</b><br/>
    • TensorFlow and PyTorch for deep learning<br/>
    • Scikit-learn for traditional ML<br/>
    • Natural Language Processing with NLTK and spaCy<br/><br/>
    
    <b>4. Automation and Scripting</b><br/>
    • System administration tasks<br/>
    • File manipulation and processing<br/>
    • Web scraping with Beautiful Soup and Scrapy
    """
    elements.append(Paragraph(applications, styles['Normal']))
    
    # Page break
    elements.append(PageBreak())
    
    # Chapter 3
    chapter3_title = Paragraph("<font size=14><b>Chapter 3: Python Best Practices</b></font>", styles['Heading1'])
    elements.append(chapter3_title)
    elements.append(Spacer(1, 12))
    
    best_practices = """
    <b>Writing Clean Code:</b><br/>
    1. Follow PEP 8 style guidelines<br/>
    2. Use meaningful variable and function names<br/>
    3. Write comprehensive docstrings<br/>
    4. Keep functions small and focused<br/>
    5. Use type hints for better code clarity<br/><br/>
    
    <b>Testing and Debugging:</b><br/>
    • Write unit tests with pytest or unittest<br/>
    • Use debugging tools like pdb<br/>
    • Implement logging for production code<br/>
    • Handle exceptions gracefully<br/><br/>
    
    <b>Performance Optimization:</b><br/>
    • Profile code to identify bottlenecks<br/>
    • Use appropriate data structures<br/>
    • Consider using NumPy for numerical operations<br/>
    • Leverage multiprocessing for CPU-bound tasks<br/>
    • Use async/await for I/O-bound operations
    """
    elements.append(Paragraph(best_practices, styles['Normal']))
    elements.append(Spacer(1, 12))
    
    # Chapter 4
    chapter4_title = Paragraph("<font size=14><b>Chapter 4: Advanced Python Concepts</b></font>", styles['Heading1'])
    elements.append(chapter4_title)
    elements.append(Spacer(1, 12))
    
    advanced_concepts = """
    <b>Decorators:</b> Decorators are a powerful feature that allows you to modify or enhance 
    functions and classes. They provide a clean syntax for wrapping functions with additional 
    functionality.<br/><br/>
    
    <b>Generators:</b> Generators are memory-efficient ways to work with large datasets. They 
    yield values one at a time instead of storing entire sequences in memory.<br/><br/>
    
    <b>Context Managers:</b> Context managers ensure proper resource management using the 'with' 
    statement. They guarantee that cleanup code runs even if an error occurs.<br/><br/>
    
    <b>Metaclasses:</b> Metaclasses are classes whose instances are classes themselves. They 
    allow you to customize class creation and behavior.
    """
    elements.append(Paragraph(advanced_concepts, styles['Justify']))
    
    # Page break
    elements.append(PageBreak())
    
    # Chapter 5
    chapter5_title = Paragraph("<font size=14><b>Chapter 5: Python Ecosystem</b></font>", styles['Heading1'])
    elements.append(chapter5_title)
    elements.append(Spacer(1, 12))
    
    ecosystem = """
    <b>Package Management:</b><br/>
    • pip: The standard package installer<br/>
    • virtualenv/venv: Create isolated Python environments<br/>
    • Poetry: Modern dependency management<br/>
    • Conda: Package manager for data science<br/><br/>
    
    <b>Popular IDEs and Editors:</b><br/>
    • PyCharm: Full-featured Python IDE<br/>
    • Visual Studio Code: Lightweight, extensible editor<br/>
    • Jupyter: Interactive notebooks for data science<br/>
    • Vim/Emacs: Terminal-based editors with Python support<br/><br/>
    
    <b>Community Resources:</b><br/>
    • Python.org: Official documentation<br/>
    • PyPI: Python Package Index<br/>
    • Stack Overflow: Q&A platform<br/>
    • GitHub: Open-source projects<br/>
    • PyCon: Python conferences worldwide
    """
    elements.append(Paragraph(ecosystem, styles['Normal']))
    elements.append(Spacer(1, 12))
    
    # Conclusion
    conclusion_title = Paragraph("<font size=14><b>Conclusion</b></font>", styles['Heading1'])
    elements.append(conclusion_title)
    elements.append(Spacer(1, 12))
    
    conclusion_text = """
    Python's combination of simplicity, power, and versatility makes it an excellent choice 
    for beginners and experts alike. Its extensive ecosystem, strong community support, and 
    wide range of applications ensure that Python will continue to be a dominant force in 
    the programming world for years to come.<br/><br/>
    
    Whether you're building web applications, analyzing data, creating machine learning 
    models, or automating tasks, Python provides the tools and libraries you need to 
    succeed. The key to mastering Python is consistent practice, exploring its vast 
    ecosystem, and engaging with the vibrant Python community.
    """
    elements.append(Paragraph(conclusion_text, styles['Justify']))
    
    # Build the PDF
    doc.build(elements)
    print(f"✅ Created {pdf_filename}")
    print(f"📄 The PDF contains information about Python programming")
    print(f"📚 You can now test the PDF ingestion feature with this file")

if __name__ == "__main__":
    create_sample_pdf()