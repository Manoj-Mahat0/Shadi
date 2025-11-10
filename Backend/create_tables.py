import pymysql
from pymysql import Error

# Database configuration for XAMPP MySQL
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'be_shadi'
}

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Connect to MySQL server without specifying database
        connection = pymysql.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password']
        )
        
        cursor = connection.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS be_shadi")
        print("Database 'be_shadi' created or already exists")
        
        connection.close()
    except Error as e:
        print(f"Error creating database: {e}")

def create_tables():
    """Create the required tables"""
    try:
        # Connect to the database
        connection = pymysql.connect(**db_config)
        cursor = connection.cursor()
        
        # Create users table
        users_table_query = """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            full_name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            phone VARCHAR(20) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            gender ENUM('MALE', 'FEMALE') NOT NULL,
            date_of_birth DATETIME NOT NULL,
            is_email_verified BOOLEAN DEFAULT FALSE,
            is_phone_verified BOOLEAN DEFAULT FALSE,
            status VARCHAR(50) DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_email (email),
            INDEX idx_phone (phone)
        )
        """
        
        cursor.execute(users_table_query)
        print("Users table created or already exists")
        
        # Create verifications table
        verifications_table_query = """
        CREATE TABLE IF NOT EXISTS verifications (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            email_otp VARCHAR(6),
            phone_otp VARCHAR(6),
            email_expires_at DATETIME,
            phone_expires_at DATETIME,
            email_attempts INT DEFAULT 0,
            phone_attempts INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(verifications_table_query)
        print("Verifications table created or already exists")
        
        # Create audit_logs table
        audit_logs_table_query = """
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            action VARCHAR(100) NOT NULL,
            details TEXT,
            ip_address VARCHAR(45),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(audit_logs_table_query)
        print("Audit logs table created or already exists")
        
        # Create profiles table
        profiles_table_query = """
        CREATE TABLE IF NOT EXISTS profiles (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL UNIQUE,
            height INT,
            weight INT,
            complexion VARCHAR(50),
            body_type VARCHAR(50),
            marital_status VARCHAR(50),
            disabilities TEXT,
            highest_education VARCHAR(100),
            college_name VARCHAR(200),
            occupation VARCHAR(100),
            company VARCHAR(200),
            annual_income DECIMAL(15,2),
            employed_in VARCHAR(50),
            father_name VARCHAR(100),
            father_occupation VARCHAR(100),
            mother_name VARCHAR(100),
            mother_occupation VARCHAR(100),
            siblings TEXT,
            family_type VARCHAR(50),
            family_values VARCHAR(50),
            family_status VARCHAR(50),
            religion VARCHAR(100),
            caste VARCHAR(100),
            sub_caste VARCHAR(100),
            gotra VARCHAR(100),
            manglik_status VARCHAR(50),
            mother_tongue VARCHAR(100),
            about_me TEXT,
            min_age_preference INT,
            max_age_preference INT,
            min_height_preference INT,
            max_height_preference INT,
            education_preference TEXT,
            occupation_preference TEXT,
            location_preference TEXT,
            religion_preference TEXT,
            diet_preference VARCHAR(50),
            marital_status_preference TEXT,
            completion_percentage INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(profiles_table_query)
        print("Profiles table created or already exists")
        
        # Create photos table
        photos_table_query = """
        CREATE TABLE IF NOT EXISTS photos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            photo_url VARCHAR(500) NOT NULL,
            is_primary BOOLEAN DEFAULT FALSE,
            thumbnail_url VARCHAR(500),
            file_size INT,
            file_format VARCHAR(10),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(photos_table_query)
        print("Photos table created or already exists")
        
        connection.commit()
        connection.close()
        
        print("All tables created successfully!")
        
    except Error as e:
        print(f"Error creating tables: {e}")

if __name__ == "__main__":
    create_database()
    create_tables()