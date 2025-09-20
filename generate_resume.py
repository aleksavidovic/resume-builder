import json
import os

# --- Configuration ---
DATA_FILE = "resume_data.json"

def load_data(file_path):
    """Loads the resume data from a JSON file."""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
        print("Please make sure 'resume_data.json' is in the same directory.")
        exit()
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from '{file_path}'.")
        print("Please check the file for syntax errors.")
        exit()

def prompt_for_choice(section_name, options):
    """
    Prompts the user to choose from a list of options.
    Each option is a dictionary with an 'id' key.
    """
    # If there's only one option, select it automatically
    if len(options) == 1:
        print(f"--> Automatically selecting the only option for {section_name}.")
        return options[0]

    print(f"\n📄 Please choose a version for '{section_name}':")
    for i, option in enumerate(options):
        # Use the 'id' for a user-friendly label
        print(f"  [{i + 1}] {option.get('id', f'Option {i + 1}')}")

    while True:
        try:
            choice = int(input("Enter the number of your choice: "))
            if 1 <= choice <= len(options):
                return options[choice - 1]
            else:
                print("Invalid number. Please try again.")
        except ValueError:
            print("Invalid input. Please enter a number.")

def generate_markdown(data, selections):
    """Builds the Markdown string from the selected data, including a YAML front matter block."""
    
    # --- YAML Front Matter for Pandoc ---
    # This block controls PDF settings.
    # pagenumbering: gobble - This is the LaTeX command to remove page numbers.
    # geometry: "margin=0.8in" - Sets the page margins.
    # fontsize: 11pt - Sets the base font size.
    yaml_front_matter = """---
pagenumbering: gobble
geometry: "margin=0.8in"
fontsize: 11pt
---
"""

    # --- Header and Contact Info ---
    # Start the markdown with the YAML block
    md = yaml_front_matter + "\n"
    md += f"# {data['contact_info']['name']}\n\n"
    md += f"_{data['contact_info']['email']} | {data['contact_info']['phone']} | {data['contact_info']['linkedin']} | {data['contact_info']['github']}_\n\n"

    # --- Summary ---
    md += "## Summary\n\n"
    md += selections['summary']['text'] + "\n\n"

    # --- Experience ---
    md += "## Experience\n\n"
    for job, desc in zip(data['experience'], selections['experience']):
        md += f"### {job['title']}\n"
        md += f"**{job['company']}** | {job['location']} | {job['dates']}\n\n"
        md += desc['text'] + "\n\n"

    # --- Skills ---
    md += "## Skills\n\n"
    for category, skills_list in selections['skills']['content'].items():
        md += f"- **{category}:** {skills_list}\n"
    md += "\n"
    
    # --- Education ---
    md += "## Education\n\n"
    for edu in data['education']:
        md += f"### {edu['degree']}\n"
        md += f"**{edu['institution']}** | {edu['location']} | {edu['dates']}\n\n"
        
    return md

def main():
    """Main function to run the resume generator."""
    print("🚀 Welcome to the Resume Generator!")
    
    # 1. Load data
    resume_data = load_data(DATA_FILE)

    # 2. Gather user selections
    selections = {}
    
    # Select summary
    selections['summary'] = prompt_for_choice("Summary", resume_data['summary'])

    # Select experience descriptions
    selections['experience'] = []
    for job in resume_data['experience']:
        job_title = f"{job['title']} at {job['company']}"
        chosen_desc = prompt_for_choice(job_title, job['descriptions'])
        selections['experience'].append(chosen_desc)
    
    # Select skills profile
    selections['skills'] = prompt_for_choice("Skills Profile", resume_data['skills'])

    # 3. Generate Markdown
    markdown_content = generate_markdown(resume_data, selections)
    
    # 4. Save the file
    output_filename = input("\nEnter a name for the output file (e.g., 'my_resume.md'): ")
    if output_filename == "--":
        output_filename = "resume.md"
    if not output_filename.endswith('.md'):
        output_filename += '.md'
    output_filename = f'markdown/{output_filename}'
        
    try:
        with open(output_filename, 'w') as f:
            f.write(markdown_content)
        print(f"\n✅ Successfully generated your resume at '{os.path.abspath(output_filename)}'")
        do_pandoc = input("Apply pandoc conversion to .pdf? (y/n)")
        if do_pandoc == "y":
            os.system(f"pandoc {output_filename} -o pdf/resume.pdf")
            os.system("xdg-open pdf/resume.pdf")
    except IOError as e:
        print(f"\n❌ Error: Could not write to file '{output_filename}'. Reason: {e}")

if __name__ == "__main__":
    main()
