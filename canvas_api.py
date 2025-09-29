import requests
import PyPDF2

from config import API_TOKEN, BASE_URL
from summarizer import summarize_text

headers = {
    "Authorization": f"Bearer {API_TOKEN}"
}

def get_user_id():
    url = f"{BASE_URL}/users/self"
    response = requests.get(url, headers = headers)
    response.raise_for_status()
    user = response.json()
    return user['id'], user['name']

def get_courses():
    url = f"{BASE_URL}/courses"
    response = requests.get(url, headers = headers)
    response.raise_for_status() # this will stop the program if the request fails.
    return response.json() # converts the response into a Python list

def get_user_courses(user_id):
    url = f"{BASE_URL}/users/{user_id}/courses"
    response = requests.get(url, headers = headers)
    response.raise_for_status() 
    return response.json() 

def get_assignments(course_id):
    url = f"{BASE_URL}/courses/{course_id}/assignments"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()

def get_submission(course_id, assignment_id):
    url = f"{BASE_URL}/courses/{course_id}/assignments/{assignment_id}/submissions/self"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()

def get_modules(course_id):
     url = f"{BASE_URL}/courses/{course_id}/modules?include[]=items"
     response = requests.get(url, headers=headers)
     response.raise_for_status()
     return response.json()

def get_files(course_id):
    url = f"{BASE_URL}/courses/{course_id}/files"
    try:
        response = requests.get(url, headers = headers)
        response.raise_for_status()
        files = response.json()
        pdf_files = [f for f in files if f.get('content-type') == 'application/pdf']
        return pdf_files
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 403:
            print(f"No permission to access files for course: {course_id}")
            return []
        else:
            raise

def print_module_files(course_id):
    modules = get_modules(course_id)
    for module in modules:
        print(f"Module: {module['name']}")
        for item in module.get("items", []):
            if item["type"] == "File":
                print(f" {item['title']} - {item['url']}")

def download_pdf(file_url, save_path="file.pdf"):
    response=requests.get(file_url, headers=headers, stream=True)
    response.raise_for_status()
    with open(save_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    return save_path

def extract_text_from_pdf(pdf_path):
    text=""
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text


def main():
    print("fetching courses!")
    user_id, name = get_user_id()
    courses = get_user_courses(user_id)

    # download_pdf()

    for course in courses:
        course_id = course.get("id")
        course_name = course.get("name")

        print(f"course name: {course_name} course_id: {course_id}")
        if not course_name: # if course name is empty.
            continue
        modules = get_modules(course_id)
        for module in modules:
            print(f"Module: {module['name']} (ID: {module['id']})")
            for item in module.get("items",[]):
                if item["type"] == "File" and item["title"].endswith(".pdf"):
                    file_url = item["url"]
                    if not file_url:
                        print(f"!!! No download URL for {item['title']}")
                        continue
                    print(f"Downloading PDF: {item['title']}")

                    pdf_path = download_pdf(file_url, save_path=item["title"])
                    pdf_text = extract_text_from_pdf(pdf_path)

                    summary = summarize_text(pdf_text)
                    print(f"    summary: {summary[:300]}")

                #     print(f"extract first 200 characters: {pdf_text[:200]}")
                # print(f"Item: {item['title']} - Type: {item['type']} - (item ID: {item['id']})")

        # files = get_files(course_id)
        # if not files:
        #     print(f"No PDFs found in this course. courseName: {course_name}")
        # else:
        #     for f in files:
        #         print(f"{f['display_name']} - URL: {f['url']}")

        # print_module_files(course_id)


    #     print(f"{course_name} (ID: {course_id})")
    #     assingments = get_assignments(course_id)
    #     for assingment in assingments:
    #         submission = get_submission(course_id, assingment["id"])
    #         score = submission.get("score")
    #         grade = submission.get("grade")

    #         print(f" {assingment['name']}")
    #         print(f" > score: {score}, Grade: {grade}")

if __name__ == "__main__":
    main()