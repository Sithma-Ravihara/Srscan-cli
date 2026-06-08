import time
import os
import re
from scanner import scan_username, deep_extract_profile_data
from exporters import save_results
from config import Colors

def clear_screen():
    os.system('clear' if os.name == 'posix' else 'cls')

def parse_text_for_intel(text, profile_dict):
    """ Bio සහ අනෙකුත් විස්තර කියවා බුද්ධි තොරතුරු වෙන්කර ගන්නා Multi-Regex Engine එක """
    if not text:
        return
        
    current_year = 2026
    
    # 1. වයස සෙවීම (උදා: I am 16, Age 22, 19 years old)
    age_matches = re.findall(r'\b(?:i am|i\'m|age|is)\s*([1-9]\d)\b', text, re.IGNORECASE)
    age_matches_alt = re.findall(r'\b([1-9]\d)\s*(?:years?\s*old|yrs?\s*old|year\s*boy|year\s*girl|yo)\b', text, re.IGNORECASE)
    all_ages = age_matches + age_matches_alt
    if all_ages:
        profile_dict["deduced_metrics"]["estimated_age"] = f"{all_ages[0]} (Scraped from Profile Bio)"
        profile_dict["deduced_metrics"]["birth_year"] = current_year - int(all_ages[0])
        
    # 2. උපන් වර්ෂය සෘජුවම තිබේදැයි බැලීම
    year_matches = re.findall(r'\b(19\d{2}|20[0-2]\d)\b', text)
    if year_matches and profile_dict["deduced_metrics"]["estimated_age"] == "Unknown":
        byear = int(year_matches[0])
        if 1950 <= byear <= current_year:
            profile_dict["deduced_metrics"]["birth_year"] = byear
            profile_dict["deduced_metrics"]["estimated_age"] = f"{current_year - byear} (Derived from Bio Year Pattern)"

    # 3. ස්ත්‍රී/පුරුෂ භාවය සෙවීම
    if re.search(r'\b(boy|bro|man|male|guy|mr|king)\b', text, re.IGNORECASE):
        profile_dict["deduced_metrics"]["estimated_gender"] = "Male (Bio Text Analysis)"
    elif re.search(r'\b(girl|sis|woman|female|lady|miss|queen|mrs)\b', text, re.IGNORECASE):
        profile_dict["deduced_metrics"]["estimated_gender"] = "Female (Bio Text Analysis)"

    # 4. රට/නගරය හඳුනා ගැනීම (ශ්‍රී ලංකාවේ ප්‍රධාන නගර සහ රටවල්)
    loc_patterns = r'\b(sri lanka|colombo|kandy|galle|jaffna|negombo|gampaha|kurunegala|matara|lk|india|uk|usa)\b'
    loc_match = re.search(loc_patterns, text, re.IGNORECASE)
    if loc_match:
        profile_dict["deduced_metrics"]["detected_location"] = loc_match.group(0).upper()

    # 5. පාසල් හෝ විශ්වවිද්‍යාල තිබේදැයි බැලීම
    inst_patterns = r'\b(school|college|uni|university|iit|sliit|uom|pera|nsbm|susl|ananda|nalanda|maris|lyceum)\b'
    inst_match = re.search(inst_patterns, text, re.IGNORECASE)
    if inst_match:
        profile_dict["deduced_metrics"]["detected_institution"] = inst_match.group(0).capitalize()

def intelligent_profile_generator(username, scan_results):
    """ දත්ත එකතු කර සාරාංශගත ප්‍රොෆයිල් එකක් සාදන ප්‍රධාන මොළය """
    current_year = 2026
    
    master_profile = {
        "resolved_name": "Not Deciphered",
        "deduced_metrics": {
            "estimated_age": "Unknown",
            "birth_year": "Unknown",
            "estimated_gender": "Unknown",
            "detected_location": "Unknown",
            "detected_institution": "Unknown"
        },
        "extracted_intel": {
            "bios": [],
            "emails": []
        }
    }
    
    # පියවර 1: යූසර්නෙම් එකේ අකුරු රටා විශ්ලේෂණය
    four_digits = re.findall(r'\d{4}', username)
    if four_digits:
        year = int(four_digits[0])
        if 1950 <= year <= current_year:
            master_profile["deduced_metrics"]["birth_year"] = year
            master_profile["deduced_metrics"]["estimated_age"] = f"{current_year - year} (Inferred from username)"
    else:
        two_digits = re.findall(r'\d{2}$', username)
        if two_digits:
            num = int(two_digits[0])
            year = 1900 + num if num > 35 else 2000 + num
            master_profile["deduced_metrics"]["birth_year"] = year
            master_profile["deduced_metrics"]["estimated_age"] = f"{current_year - year} (Inferred from username)"
            
    un_lower = username.lower()
    if any(w in un_lower for w in ["boy", "mr", "man", "bro", "king"]):
        master_profile["deduced_metrics"]["estimated_gender"] = "Male (Username pattern)"
    elif any(w in un_lower for w in ["girl", "miss", "mrs", "queen", "sis"]):
        master_profile["deduced_metrics"]["estimated_gender"] = "Female (Username pattern)"
        
    if "_lk" in un_lower or "sl_" in un_lower or un_lower.endswith("lk"):
        master_profile["deduced_metrics"]["detected_location"] = "SRI LANKA (LK Context)"

    # පියවර 2: සොයාගත් ප්‍රොෆයිල් ඇතුලට රිංගා දත්ත සූරා ගැනීම
    print(f"{Colors.YELLOW}[*] Launching Deep Context Web Scraping across targets...{Colors.RESET}")
    for target in scan_results:
        site_name = target["site"]
        html_content = target.get("html")
        
        intel = deep_extract_profile_data(html_content, site_name)
        
        if intel["real_name"] and master_profile["resolved_name"] == "Not Deciphered":
            master_profile["resolved_name"] = intel["real_name"]
            
        if intel["bio"]:
            master_profile["extracted_intel"]["bios"].append({site_name: intel["bio"]})
            # බයෝ එක ස්මාර්ට් ඇනලයිසර් එකට යැවීම
            parse_text_for_intel(intel["bio"], master_profile)
            
        if intel["emails"]:
            master_profile["extracted_intel"]["emails"].extend(intel["emails"])
            
    master_profile["extracted_intel"]["emails"] = list(set(master_profile["extracted_intel"]["emails"]))
    return master_profile

def print_banner():
    banner = f"{Colors.MAGENTA}{Colors.BOLD}" + r"""
 ██▓▒█▀██▀▀▀ ▄▄▄       ▄████▄   ██ ▄█▀ ▄▄▄       ██▓     
 ▓██░▒  ▒██   ▒████▄    ▒██▀ ▀█   ██▄█▒ ▒████▄    ▓██▒     
 ▓██░▒  ░██   ▒██  ▀█▄  ▒▓█    ▄ ▓███▄░ ▒██  ▀█▄  ▒██░     
 ▒██▄▄▄▄██▓  ░██▄▄▄▄██ ▒▓▓▄ ▄██▒▓██ █▄ ░██▄▄▄▄██ ▒██░     
 ░ ▒████▒▓░   ▓█   ▓██▒▒ ▓███▀ ░▒██▒ █▄ ▓█   ▓██▒░██████▒ 
 ░ ▒░▒░▒░ ░   ▒▒   ▓▒█░░ ░▒ ▒  ░▒ ▒▒ ▓▒ ▒▒   ▓▒█░░ ▒░▓  ░ 
   ░ ▒ ▒░ ░    ▒   ▒▒ ░  ░  ▒   ░ ░▒ ▒░  ▒   ▒▒ ░░ ░ ▒  ░ 
 ░ ░ ░ ▒ ░    ░   ▒   ░        ░ ░░ ░   ░   ▒     ░ ░    
       ░          ░  ░░ ░      ░  ░         ░  ░    ░  ░ 
                       ░                                  
    """ + f"{Colors.CYAN}v5.0 PREMIER INTELLIGENCE ENGINE | ULTRA-PRO OSINT{Colors.RESET}"
    print(banner)
    print(f"{Colors.YELLOW}================================================================{Colors.RESET}\n")

def main():
    clear_screen()
    print_banner()
    
    try:
        raw_username = input(f"{Colors.BOLD}Enter target username ❯ {Colors.RESET}").strip()
        if not raw_username:
            print(f"\n{Colors.RED}[!] Error: Username field is empty!{Colors.RESET}")
            return
            
        username = raw_username.replace(" ", "-") if " " in raw_username else raw_username
        start_time = time.time()
        
        # 1. වෙබ් අඩවි ස්කෑන් කිරීම
        scan_results = scan_username(username)
        
        # 2. බුද්ධි තොරතුරු විශ්ලේෂණය සහ එකතු කිරීම
        consolidated_profile = intelligent_profile_generator(username, scan_results)
        end_time = time.time()
        
        # 3. වාර්තා සුරැකීම
        save_results(scan_results, username, end_time - start_time, consolidated_profile)
        
    except KeyboardInterrupt:
        print(f"\n\n{Colors.RED}[!] Operational routine terminated. Exiting structural environment...{Colors.RESET}")

if __name__ == "__main__":
    main()
