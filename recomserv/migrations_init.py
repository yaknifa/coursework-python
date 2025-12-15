from recomserv.database import engine, Base

Base.metadata.create_all(bind=engine)

print("Recom service DB tables created:")
print("  - zap_profiles: user recommendation profiles")
print("  - zap_recs: individual recommendations")
print("  - view_history: watched cartoons tracking")
