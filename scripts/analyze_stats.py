import json
from pathlib import Path
from tinydb import TinyDB
from collections import Counter

def analyze_logs():
    db_path = Path("/Users/imchaewon/git/dev-mcp/.data/db.json")
    if not db_path.exists():
        print("DB file not found.")
        return
        
    db = TinyDB(db_path)
    table = db.table('mcp_audit_log')
    logs = table.all()
    
    if not logs:
        print("No logs found.")
        return
        
    print(f"Total logs: {len(logs)}")
    
    # 1. User requests
    user_counts = Counter(log.get('user_id') for log in logs if log.get('user_id'))
    if user_counts:
        print("\n--- User Request Stats ---")
        most_active_user = user_counts.most_common(1)[0]
        least_active_user = user_counts.most_common()[-1]
        print(f"Most active user: {most_active_user[0]} ({most_active_user[1]} requests)")
        print(f"Least active user: {least_active_user[0]} ({least_active_user[1]} requests)")
        print("All users:", dict(user_counts))
        
    # 2. Confluence pages
    # We need to look inside args_json for confluence-related tools.
    # What tool name handles confluence? Let's check all tools.
    tool_counts = Counter(log.get('tool_name') for log in logs if log.get('tool_name'))
    print("\n--- Tool Usage Stats ---")
    print(dict(tool_counts))
    
    confluence_pages = Counter()
    for log in logs:
        tool_name = log.get('tool_name', '')
        args_str = log.get('args_json', '{}')
        try:
            args = json.loads(args_str)
            # Assuming tool names might be something like 'read_confluence', 'search_confluence' 
            # Or the args might have 'page_id', 'url', 'title'
            if 'confluence' in tool_name.lower():
                # Extract page info, assuming 'url' or 'page_id' is passed
                page_identifier = args.get('url') or args.get('page_id') or args.get('title')
                if page_identifier:
                    confluence_pages[page_identifier] += 1
            # Or maybe the tool is generic like 'web_fetch' or 'read_document'
            elif 'url' in args and 'confluence' in str(args['url']).lower():
                confluence_pages[args['url']] += 1
        except Exception:
            pass
            
    if confluence_pages:
        print("\n--- Confluence Page Stats ---")
        most_req_page = confluence_pages.most_common(1)[0]
        least_req_page = confluence_pages.most_common()[-1]
        print(f"Most requested page: {most_req_page[0]} ({most_req_page[1]} requests)")
        print(f"Least requested page: {least_req_page[0]} ({least_req_page[1]} requests)")
        print("All pages:", dict(confluence_pages))
    else:
        print("\n--- Confluence Page Stats ---")
        print("No confluence page requests found in the current logs.")

if __name__ == "__main__":
    analyze_logs()
