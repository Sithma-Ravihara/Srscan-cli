import json
import csv
import os
from datetime import datetime
from config import Colors

def save_results(results, username, time_taken, consolidated_profile):
    if not os.path.exists('reports'):
        os.makedirs('reports')
        
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    base_filename = f"reports/{username}_{timestamp}"
    
    clean_results = [{"site": r["site"], "url": r["url"]} for r in results]
    
    # Advanced Intelligence JSON Structure
    report_data = {
        "intel_metadata": {
            "target": username,
            "scan_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "duration_sec": round(time_taken, 2),
            "total_footprints": len(results)
        },
        "consolidated_profile": consolidated_profile,
        "raw_endpoints": clean_results
    }
    
    with open(f"{base_filename}.json", "w", encoding='utf-8') as f:
        json.dump(report_data, f, indent=4, ensure_ascii=False)
        
    with open(f"{base_filename}.csv", "w", newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Site Name", "URL", "Status"])
        for r in results:
            writer.writerow([r['site'], r['url'], r['status']])
            
    print(f"\n{Colors.GREEN}{Colors.BOLD}╔══════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}║   DEEP INTELLIGENCE PROFILING COMPLETED                      ║{Colors.RESET}")
    print(f"{Colors.GREEN}{Colors.BOLD}╚══════════════════════════════════════════════════════════════╝{Colors.RESET}")
    print(f" {Colors.CYAN}• Target Identity  : {Colors.BOLD}{username}{Colors.RESET}")
    print(f" {Colors.CYAN}• Resolved Name    : {Colors.GREEN}{Colors.BOLD}{consolidated_profile['resolved_name']}{Colors.RESET}")
    print(f" {Colors.CYAN}• Estimated Age    : {Colors.YELLOW}{consolidated_profile['deduced_metrics']['estimated_age']}{Colors.RESET}")
    print(f" {Colors.CYAN}• Deduced Gender   : {Colors.YELLOW}{consolidated_profile['deduced_metrics']['estimated_gender']}{Colors.RESET}")
    print(f" {Colors.CYAN}• Located Context  : {Colors.YELLOW}{consolidated_profile['deduced_metrics']['detected_location']}{Colors.RESET}")
    print(f" {Colors.CYAN}• Institution/Uni  : {Colors.YELLOW}{consolidated_profile['deduced_metrics']['detected_institution']}{Colors.RESET}")
    print(f" {Colors.CYAN}• Discovered Leaks : {Colors.RED}{', '.join(consolidated_profile['extracted_intel']['emails']) if consolidated_profile['extracted_intel']['emails'] else 'None Detected'}{Colors.RESET}")
    print(f" {Colors.CYAN}• JSON Report Log  : {Colors.UNDERLINE}{base_filename}.json{Colors.RESET}\n")
