from app import create_app
from app.extensions import db

app = create_app()

if __name__ == '__main__':
    # create db tables if they dont exit
    with app.app_context():
        db.create_all()
        print("Database tables created successfully")

    # run the dev server
    print("🚀 Starting KYC/KYB API server...")
    print("📍 API will be available at: http://localhost:5000")
    print("🔍 Health check: http://localhost:5000/")

    app.run(
        host='0.0.0.0', #allow external connections
        port=5000,
        debug=True
    )