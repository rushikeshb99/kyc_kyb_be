""" Run this file once to set up db *** python create_db.py *** """
from app import create_app
from app.extensions import db
from app.models.admin import AdminUser

def create_database():
    # create db and add initial data
    app = create_app()

    with app.app_context():
        print("Creating database tables...")
        
        # Create all tables
        db.create_all()

        # create default admin user
        admin_email = 'admin@kyc.com'
        existing_admin = AdminUser.query.filter_by(email=admin_email).first()

        if not existing_admin:
            admin = AdminUser(
                email=admin_email,
                first_name="Admin",
                last_name="User",
                role="admin",
                permissions={
                    "can_review": True,
                    "can_approve": True,
                    "can_manage_users": True
                }
            )
            admin.set_password("admin123")

            db.session.add(admin)
            db.session.commit()
            print(f"✅ Created admin user: {admin_email} / admin123")
        else:
            print("ℹ️  Admin user already exists")
        
        print("✅ Database setup complete!")
        print("\n📋 Next steps:")
        print("1. Run: python run.py")
        print("2. Test API at: http://localhost:5000")
        print("3. Register a user: POST /api/auth/register")

if __name__ == "__main__":
    create_database()