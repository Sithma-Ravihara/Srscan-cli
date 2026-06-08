import requests
import concurrent.futures
import re
from bs4 import BeautifulSoup
from config import SITES, get_random_agent, Colors

def check_single_site(name, url_template, username):
    url = url_template.format(username)
    headers = {
        'User-Agent': get_random_agent(),
        'Accept-Language': 'en-US,en;q=0.9',
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=6, allow_redirects=True)
        if response.status_code == 200:
            page_text = response.text.lower()
            negative_indicators = [
                "page not found", "doesn't exist", "404 error", 
                "user not found", "cannot find", "not a registered user"
            ]
            if not any(indicator in page_text for indicator in negative_indicators):
                print(f"{Colors.GREEN}[+] {name.ljust(15)} : {Colors.BOLD}{url}{Colors.RESET}")
                return {"site": name, "url": url, "status": "Found", "html": response.text}
        print(f"{Colors.RED}[-] {name.ljust(15)} : Not Found{Colors.RESET}")
        return None
    except requests.exceptions.Timeout:
        print(f"{Colors.YELLOW}[!] {name.ljust(15)} : Connection Timeout{Colors.RESET}")
        return None
    except Exception:
        print(f"{Colors.YELLOW}[!] {name.ljust(15)} : Error Occurred{Colors.RESET}")
        return None

def deep_extract_profile_data(html_content, site_name):
    """ විවෘත සයිට්ස් වල HTML එක ඇතුලෙන්ම දත්ත සූරා ගැනීම """
    data = {"real_name": None, "bio": None, "emails": []}
    if not html_content:
        return data
        
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        
        if site_name == "GitHub":
            name_tag = soup.find('span', itemprop='name')
            if name_tag: data["real_name"] = name_tag.text.strip()
            bio_tag = soup.find(class_='js-user-profile-bio')
            if bio_tag: data["bio"] = bio_tag.text.strip()
            
        elif site_name == "Reddit":
            name_tag = soup.find('h1')
            if name_tag: data["real_name"] = name_tag.text.strip()
            bio_tag = soup.find(id='profile--bio-description')
            if bio_tag: data["bio"] = bio_tag.text.strip()
            
        # සයිට් එකේ ඕනෑම තැනක හැංගිලා තියෙන ඊමේල් ලිපින Regex මඟින් අල්ලා ගැනීම
        raw_text = soup.get_text()
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', raw_text)
        if emails:
            data["emails"] = list(set(emails))
            
    except Exception:
        pass
    return data

def scan_username(username):
    results = []
    print(f"\n{Colors.MAGENTA}[*] Target Username : {Colors.BOLD}{username}{Colors.RESET}")
    print(f"{Colors.MAGENTA}[*] Core Engine     : Multi-vector scanning initialized...{Colors.RESET}\n")

    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        futures = {
            executor.submit(check_single_site, name, url_template, username): name 
            for name, url_template in SITES.items()
        }
        for future in concurrent.futures.as_completed(futures):
            res = future.result()
            if res:
                results.append(res)
    return results
