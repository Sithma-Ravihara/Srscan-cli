import os
import time
import re
import json
import csv
import random
import urllib.parse
import concurrent.futures
import requests
import whois
from bs4 import BeautifulSoup
from PIL import Image
from PIL.ExifTags import TAGS

# ==========================================
# COLOR CONFIGURATION
# ==========================================
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# ==========================================
# GLOBAL CONSTANTS & TARGETS
# ==========================================
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/122.0',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1'
]

SITES = {
    "Instagram": "https://www.instagram.com/{}",
    "GitHub": "https://github.com/{}",
    "Twitter/X": "https://x.com/{}",
    "Facebook": "https://www.facebook.com/{}",
    "Reddit": "https://www.reddit.com/user/{}",
    "Pinterest": "https://www.pinterest.com/{}",
    "Tumblr": "https://{}.tumblr.com",
    "Flickr": "https://www.flickr.com/people/{}",
    "Vimeo": "https://vimeo.com/{}",
    "SoundCloud": "https://soundcloud.com/{}",
    "Medium": "https://medium.com/@{}",
    "About.me": "https://about.me/{}",
    "Patreon": "https://www.patreon.com/{}",
    "BitBucket": "https://bitbucket.org/{}/",
    "GitLab": "https://gitlab.com/{}",
    "Dev.to": "https://dev.to/{}",
    "Linktree": "https://linktr.ee/{}",
    "TikTok": "https://www.tiktok.com/@{}",
    "Twitch": "https://www.twitch.tv/{}",
    "Telegram": "https://t.me/{}",
    "Codecademy": "https://www.codecademy.com/profiles/{}",
    "Kaggle": "https://www.kaggle.com/{}"
}

def clear_screen():
    os.system('clear' if os.name == 'posix' else 'cls')

# ==========================================
# MODULE 1: SMART USERNAME SCANNER ENGINES
# ==========================================
def check_single_site(name, url_template, username):
    url = url_template.format(username)
    headers = {'User-Agent': random.choice(USER_AGENTS)}
    try:
        response = requests.get(url, headers=headers, timeout=5, allow_redirects=True)
        if response.status_code == 200:
            page_text = response.text.lower()
            negatives = ["page not found", "doesn't exist", "404 error", "user not found", "cannot find"]
            if not any(nd in page_text for nd in negatives):
                print(f"{Colors.GREEN}[+] {name.ljust(15)} : {url}{Colors.RESET}")
                return {"site": name, "url": url, "status": "Found", "html": response.text}
        print(f"{Colors.RED}[-] {name.ljust(15)} : Not Found{Colors.RESET}")
        return None
    except Exception:
        return None

def deep_extract_profile_data(html_content, site_name):
    data = {"real_name": None, "bio": None, "emails": []}
    if not html_content: return data
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        if site_name == "GitHub":
            nt = soup.find('span', itemprop='name')
            if nt: data["real_name"] = nt.text.strip()
            bt = soup.find(class_='js-user-profile-bio')
            if bt: data["bio"] = bt.text.strip()
        elif site_name == "Reddit":
            nt = soup.find('h1')
            if nt: data["real_name"] = nt.text.strip()
            bt = soup.find(id='profile--bio-description')
            if bt: data["bio"] = bt.text.strip()
            
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', soup.get_text())
        if emails: data["emails"] = list(set(emails))
    except Exception: pass
    return data

def parse_text_for_intel(text, profile):
    if not text: return
    # Age Parsing Logic
    age_m = re.findall(r'\b(?:i am|i\'m|age|is)\s*([1-9]\d)\b', text, re.IGNORECASE)
    age_m_alt = re.findall(r'\b([1-9]\d)\s*(?:years?\s*old|yrs?\s*old|year\s*boy|year\s*girl|yo)\b', text, re.IGNORECASE)
    all_ages = age_m + age_m_alt
    if all_ages:
        profile["deduced_metrics"]["estimated_age"] = f"{all_ages[0]} (From Bio)"
        profile["deduced_metrics"]["birth_year"] = 2026 - int(all_ages[0])
    # Gender Parsing Logic
    if re.search(r'\b(boy|bro|man|male|guy|mr|king)\b', text, re.IGNORECASE):
        profile["deduced_metrics"]["estimated_gender"] = "Male (Bio Analysis)"
    elif re.search(r'\b(girl|sis|woman|female|lady|miss|queen)\b', text, re.IGNORECASE):
        profile["deduced_metrics"]["estimated_gender"] = "Female (Bio Analysis)"

def run_username_scanner():
    username = input(f"\nEnter target username ❯ {Colors.BOLD}").strip()
    if not username: return
    start_time = time.time()
    results = []
    
    print(f"\n{Colors.MAGENTA}[*] Core Engine: Scanning 22+ premium vectors...{Colors.RESET}\n")
    with concurrent.futures.ThreadPoolExecutor(max_workers=15) as executor:
        futures = {executor.submit(check_single_site, name, template, username): name for name, template in SITES.items()}
        for f in concurrent.futures.as_completed(futures):
            res = f.result()
            if res: results.append(res)
            
    # Process Intelligence Consolidation
    profile = {
        "resolved_name": "Not Deciphered",
        "deduced_metrics": {"estimated_age": "Unknown", "birth_year": "Unknown", "estimated_gender": "Unknown"}
    }
    
    print(f"\n{Colors.YELLOW}[*] Processing Deep Profiler Logic...{Colors.RESET}")
    for target in results:
        intel = deep_extract_profile_data(target.get("html"), target["site"])
        if intel["real_name"] and profile["resolved_name"] == "Not Deciphered":
            profile["resolved_name"] = intel["real_name"]
        if intel["bio"]:
            parse_text_for_intel(intel["bio"], profile)
            
    # Save Report
    if not os.path.exists('reports'): os.makedirs('reports')
    filename = f"reports/{username}_intel.json"
    with open(filename, "w", encoding='utf-8') as f:
        json.dump({"target": username, "profile": profile}, f, indent=4)
        
    print(f"\n{Colors.GREEN}{Colors.BOLD}╔═════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}║   SCAN & INTELLIGENCE PROFILING COMPLETED           ║{Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}╚═════════════════════════════════════════════════════╝{Colors.RESET}")
    print(f" • Resolved Name  : {profile['resolved_name']}")
    print(f" • Deduced Age    : {profile['deduced_metrics']['estimated_age']}")
    print(f" • Likely Gender  : {profile['deduced_metrics']['estimated_gender']}")
    print(f" • JSON Profiles  : {filename}\n")
    input("Press Enter to return to Menu...")

# ==========================================
# MODULE 2: DOMAIN & WHOIS SCANNER
# ==========================================
def run_domain_scanner():
    domain = input("\nEnter target domain (e.g., google.com) ❯ ").strip()
    if not domain: return
    print(f"\n{Colors.YELLOW}[*] Querying WHOIS Matrix Registry...{Colors.RESET}")
    try:
        w = whois.whois(domain)
        print(f"{Colors.CYAN} • Registrar    : {w.registrar}")
        print(f" • WHOIS Server : {w.whois_server}")
        print(f" • Creation Date: {w.creation_date}")
        print(f" • Registrant Em: {w.emails}{Colors.RESET}\n")
    except Exception as e:
        print(f"{Colors.RED}[!] Resolution Failure: {e}{Colors.RESET}\n")
    input("Press Enter to return to Menu...")

# ==========================================
# MODULE 3: IP GEOLOCATION TRACKER
# ==========================================
def run_ip_tracker():
    ip = input("\nEnter Target IP Address ❯ ").strip()
    if not ip: return
    print(f"\n{Colors.YELLOW}[*] Requesting Geolocation Routing Nodes...{Colors.RESET}")
    try:
        res = requests.get(f"http://ip-api.com/json/{ip}").json()
        if res['status'] == 'success':
            print(f"{Colors.CYAN} • Country Code : {res['countryCode']} - {res['country']}")
            print(f" • Region/State : {res['regionName']}")
            print(f" • City/Locality: {res['city']}")
            print(f" • ISP Provider : {res['isp']}")
            print(f" • Coordinates  : Lat {res['lat']} / Lon {res['lon']}{Colors.RESET}\n")
        else:
            print(f"{Colors.RED}[!] IP lookup blocked or invalid payload.{Colors.RESET}\n")
    except Exception as e:
        print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}\n")
    input("Press Enter to return to Menu...")

# ==========================================
# MODULE 4: IMAGE METADATA (EXIF) EXTRACTOR
# ==========================================
def run_metadata_extractor():
    img_path = input("\nEnter local image path (e.g., target.jpg) ❯ ").strip()
    if not img_path or not os.path.exists(img_path):
        print(f"{Colors.RED}[!] File path not found.{Colors.RESET}\n")
        input("Press Enter to return to Menu...")
        return
    print(f"\n{Colors.YELLOW}[*] Parsing Internal Binary Structure (EXIF)...{Colors.RESET}")
    try:
        img = Image.open(img_path)
        exif = img.getexif()
        if not exif:
            print(f"{Colors.RED}[-] No EXIF Headers embedded in this file.{Colors.RESET}\n")
        else:
            for tag_id in exif:
                tag = TAGS.get(tag_id, tag_id)
                data = exif.get(tag_id)
                if isinstance(data, bytes): data = data.decode('utf-8', errors='ignore')
                print(f"{Colors.CYAN} • {str(tag).ljust(20)}: {data}{Colors.RESET}")
            print("")
    except Exception as e:
        print(f"{Colors.RED}[!] Parsing Error: {e}{Colors.RESET}\n")
    input("Press Enter to return to Menu...")

# ==========================================
# MODULE 5: GOOGLE DORKS GENERATOR
# ==========================================
def run_dork_generator():
    target = input("\nEnter Target Entity/Company Name ❯ ").strip()
    if not target: return
    print(f"\n{Colors.YELLOW}[*] Compiling Advanced Search Query Vectors...{Colors.RESET}\n")
    dorks = {
        "Exposed PDFs & Docs"  : f'filetype:pdf "{target}"',
        "Leaked Excel Sheets"   : f'filetype:xlsx "{target}"',
        "Target Forum Threads"  : f'"{target}" (site:reddit.com OR site:quora.com)',
        "Corporate LinkedIn"    : f'site:linkedin.com/in "{target}"'
    }
    for title, query in dorks.items():
        encoded_query = urllib.parse.quote(query)
        link = f"https://www.google.com/search?q={encoded_query}"
        print(f"{Colors.GREEN}[+] {title}{Colors.RESET}")
        print(f"    Vector: {Colors.CYAN}{query}{Colors.RESET}")
        print(f"    URL   : {Colors.UNDERLINE}{link}{Colors.RESET}\n")
    input("Press Enter to return to Menu...")

# ==========================================
# CORE CONTROLLER & MAIN INTERFACE
# ==========================================
def main():
    while True:
        clear_screen()
        print(f"{Colors.BOLD}{Colors.MAGENTA}" + r"""
  ▒█████   ███▄ ▄███▓ ▓█████   ▄████  ▄▄▄      
 ▒██▒  ██▒▓██▒▀█▀ ██▒ ▓█   ▀  ██▒ ▀█▒▒████▄    
 ▒██░  ██▒▓██    ▓██░ ▒███   ▓██░ ▄▄▄░▒██  ▀█▄  
 ▒██   ██░▒██    ▒██  ▒▓█  ▄ ▀█████▀▄░██▄▄▄▄██ 
 ░ ████▓▒░▒██▒   ░██▒ ░▒████▒▒▀███▀▀▀  ▓█   ▓██▒
 ░ ▒░▒░▒░ ░ ▒░   ░  ░ ░░ ▒░ ░░▀ ▀▒     ▒▒   ▓▒█░
   ░ ▒ ▒░ ░  ░      ░  ░ ░  ░  ░  ▒      ▒   ▒▒ ░
 ░ ░ ░ ▒  ░      ░       ░     ░  ░░     ▒   ▒   
     ░ ░         ░       ░  ░        ░       ░  ░
        """ + f"{Colors.RESET}")
    
        print(f"{Colors.CYAN}{Colors.BOLD}       --- OMEGA CYBER INTELLIGENCE ENGINE v6.0 ---{Colors.RESET}")
        print(f"{Colors.YELLOW}========================================================={Colors.RESET}")
        print(f"{Colors.BOLD} [1] Deep Username Scanner (Smart Profile Parser)")
        print(" [2] Domain Registrant Lookup (WHOIS Matrix)")
        print(" [3] IP Geolocation Routing Tracker")
        print(" [4] Local File Metadata Extractor (EXIF)")
        print(" [5] Cyber Recon Intelligence Dork Generator")
        print(f" [0] Terminate Core Routine (Exit){Colors.RESET}")
        print(f"{Colors.YELLOW}========================================================={Colors.RESET}")
        
        choice = input(f"{Colors.BOLD}Select Strategic Vector (0-5) ❯ {Colors.RESET}").strip()
        
        if choice == '1': run_username_scanner()
        elif choice == '2': run_domain_scanner()
        elif choice == '3': run_ip_tracker()
        elif choice == '4': run_metadata_extractor()
        elif choice == '5': run_dork_generator()
        elif choice == '0':
            print(f"\n{Colors.RED}[!] Shutting down tactical interfaces. Goodbye!{Colors.RESET}\n")
            break
        else:
            print(f"\n{Colors.RED}[!] Tactical error: Option out of boundaries.{Colors.RESET}")
            time.sleep(1)

if __name__ == "__main__":
    main()

