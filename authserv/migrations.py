import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from authserv.database import engine
from authserv.models import Base

def run_migrations():
    try:
        Base.metadata.create_all(bind=engine)
        print("authdb tables +")
    except Exception as e:
        print(f"{e}")
        raise

if __name__ == "__main__":
    run_migrations()
