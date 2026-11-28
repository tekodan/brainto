import os

inbox_dir = "/home/coraje/brainto/Inbox"

def process_inbox():
    if not os.path.exists(inbox_dir):
        return
    
    items = [f for f in os.listdir(inbox_dir) if f != "README.md" and not f.startswith(".")]
    if not items:
        return

    print(f"[Inbox Processor]: Encontrados {len(items)} elementos pendientes en el Inbox.")

if __name__ == "__main__":
    process_inbox()
