import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from authserv.database import SessionLocal
from authserv.models import UserEntity
from authserv.security import crypt_pass

db = SessionLocal()

existing_admin = db.query(UserEntity).filter_by(login_name="admin").first()
if existing_admin:
    print(f"Admin user already exists (id={existing_admin.id})")
    db.close()
    sys.exit(0)

admin = UserEntity(
    login_name="admin",
    passhash_blob=crypt_pass("admin123"),
    user_role="admin",
    genre_matrix=[]
)

db.add(admin)
db.commit()
print(f"Admin user created successfully (id={admin.id}, login=admin, password=admin123)")
db.close()
