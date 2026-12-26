import re
import requests

URL = "https://kalimatimarket.gov.np/price"
html = requests.get(URL, headers={"User-Agent": "student-project"}, timeout=30).text

for form in re.findall(r"<form.*?</form>", html, flags=re.S):
    print(re.findall(r"<(?:form|input|select|button)[^>]*>", form))
    print("-----")