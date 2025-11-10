import pymysql
from pymysql import Error

# Database configuration for XAMPP MySQL
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'be_shadi'
}

def reset_database():
    """Drop and recreate all tables"""
    try:
        # Connect to the database
        connection = pymysql.connect(**db_config)
        cursor = connection.cursor()
        
        # Disable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        
        # Drop all tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        for table in tables:
            cursor.execute(f"DROP TABLE IF EXISTS {table[0]}")
            print(f"Dropped table: {table[0]}")
        
        # Re-enable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        
        print("Tables dropped successfully")
        
        # Create users table
        users_table_query = """
        CREATE TABLE users (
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
        print("Users table created")
        
        # Create verifications table
        verifications_table_query = """
        CREATE TABLE verifications (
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
        print("Verifications table created")
        
        # Create audit_logs table
        audit_logs_table_query = """
        CREATE TABLE audit_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            action VARCHAR(100) NOT NULL,
            details TEXT,
            ip_address VARCHAR(45),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(audit_logs_table_query)
        print("Audit logs table created")
        
        # Create profiles table
        profiles_table_query = """
        CREATE TABLE profiles (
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
        print("Profiles table created")
        
        # Create photos table
        photos_table_query = """
        CREATE TABLE photos (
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
        print("Photos table created")
        
        # Create likes table
        likes_table_query = """
        CREATE TABLE likes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            liked_user_id INT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (liked_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(likes_table_query)
        print("Likes table created")
        
        # Create matches table
        matches_table_query = """
        CREATE TABLE matches (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user1_id INT NOT NULL,
            user2_id INT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user1_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (user2_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(matches_table_query)
        print("Matches table created")
        
        # Create blocks table
        blocks_table_query = """
        CREATE TABLE blocks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            blocked_user_id INT NOT NULL,
            reason VARCHAR(200),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (blocked_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(blocks_table_query)
        print("Blocks table created")
        
        # Create reports table
        reports_table_query = """
        CREATE TABLE reports (
            id INT AUTO_INCREMENT PRIMARY KEY,
            reporter_user_id INT NOT NULL,
            reported_user_id INT NOT NULL,
            reason VARCHAR(50),
            details TEXT,
            status VARCHAR(20) DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resolved_at TIMESTAMP NULL,
            FOREIGN KEY (reporter_user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (reported_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(reports_table_query)
        print("Reports table created")
        
        # Create skips table
        skips_table_query = """
        CREATE TABLE skips (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            skipped_user_id INT NOT NULL,
            expires_at TIMESTAMP NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (skipped_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(skips_table_query)
        print("Skips table created")
        
        # Create chats table
        chats_table_query = """
        CREATE TABLE chats (
            id INT AUTO_INCREMENT PRIMARY KEY,
            match_id INT NOT NULL,
            name VARCHAR(200),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (match_id) REFERENCES matches(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(chats_table_query)
        print("Chats table created")
        
        # Create messages table
        messages_table_query = """
        CREATE TABLE messages (
            id INT AUTO_INCREMENT PRIMARY KEY,
            chat_id INT NOT NULL,
            sender_id INT NOT NULL,
            content TEXT NOT NULL,
            is_read BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE,
            FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(messages_table_query)
        print("Messages table created")
        
        # Create notifications table
        notifications_table_query = """
        CREATE TABLE notifications (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            type VARCHAR(50) NOT NULL,
            title VARCHAR(200),
            message TEXT,
            is_read BOOLEAN DEFAULT FALSE,
            related_id INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(notifications_table_query)
        print("Notifications table created")
        
        # Create chat_timers table
        chat_timers_table_query = """
        CREATE TABLE chat_timers (
            id INT AUTO_INCREMENT PRIMARY KEY,
            chat_id INT NOT NULL UNIQUE,
            timer_started_at TIMESTAMP NULL,
            timer_expires_at TIMESTAMP NULL,
            is_active BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(chat_timers_table_query)
        print("Chat Timers table created")
        
        # Create security_logs table
        security_logs_table_query = """
        CREATE TABLE security_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            chat_id INT NOT NULL,
            message_content TEXT NOT NULL,
            violation_type VARCHAR(50),
            violation_details TEXT,
            action_taken VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(security_logs_table_query)
        print("Security Logs table created")
        
        # Create meetings table
        meetings_table_query = """
        CREATE TABLE meetings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            match_id INT NOT NULL,
            requester_user_id INT NOT NULL,
            responder_user_id INT NOT NULL,
            meeting_number INT DEFAULT 1,
            proposed_date DATE NOT NULL,
            proposed_time VARCHAR(20) NOT NULL,
            location VARCHAR(200) NOT NULL,
            message TEXT,
            status VARCHAR(20) DEFAULT 'PENDING',
            response_message TEXT,
            counter_proposal_date DATE NULL,
            counter_proposal_time VARCHAR(20) NULL,
            counter_proposal_location VARCHAR(200) NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (match_id) REFERENCES matches(id) ON DELETE CASCADE,
            FOREIGN KEY (requester_user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (responder_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(meetings_table_query)
        print("Meetings table created")
        
        # Create calendar_events table
        calendar_events_table_query = """
        CREATE TABLE calendar_events (
            id INT AUTO_INCREMENT PRIMARY KEY,
            meeting_id INT NOT NULL,
            event_title VARCHAR(200) NOT NULL,
            event_description TEXT,
            start_datetime TIMESTAMP NULL,
            end_datetime TIMESTAMP NULL,
            location VARCHAR(200),
            reminder_times TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (meeting_id) REFERENCES meetings(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(calendar_events_table_query)
        print("Calendar Events table created")
        
        # Create meeting_feedback table
        meeting_feedback_table_query = """
        CREATE TABLE meeting_feedback (
            id INT AUTO_INCREMENT PRIMARY KEY,
            meeting_id INT NOT NULL,
            user_id INT NOT NULL,
            rating INT,
            decision VARCHAR(20),
            comments TEXT,
            red_flags TEXT,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (meeting_id) REFERENCES meetings(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(meeting_feedback_table_query)
        print("Meeting Feedback table created")
        
        # Create family_inquiries table
        family_inquiries_table_query = """
        CREATE TABLE family_inquiries (
            id INT AUTO_INCREMENT PRIMARY KEY,
            match_id INT NOT NULL,
            initiator_user_id INT NOT NULL,
            family_background TEXT,
            financial_expectations TEXT,
            living_arrangements TEXT,
            career_plans TEXT,
            children_planning TEXT,
            religious_practices TEXT,
            special_requirements TEXT,
            status VARCHAR(20) DEFAULT 'PENDING',
            revision_count INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (match_id) REFERENCES matches(id) ON DELETE CASCADE,
            FOREIGN KEY (initiator_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(family_inquiries_table_query)
        print("Family Inquiries table created")
        
        # Create inquiry_revisions table
        inquiry_revisions_table_query = """
        CREATE TABLE inquiry_revisions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            family_inquiry_id INT NOT NULL,
            reviser_user_id INT NOT NULL,
            changes_suggested TEXT,
            comments TEXT,
            revision_number INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (family_inquiry_id) REFERENCES family_inquiries(id) ON DELETE CASCADE,
            FOREIGN KEY (reviser_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(inquiry_revisions_table_query)
        print("Inquiry Revisions table created")
        
        # Create family_meetings table
        family_meetings_table_query = """
        CREATE TABLE family_meetings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            match_id INT NOT NULL,
            proposed_date DATETIME NOT NULL,
            venue_type VARCHAR(50),
            dietary_preferences VARCHAR(50),
            special_requirements TEXT,
            status VARCHAR(20) DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (match_id) REFERENCES matches(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(family_meetings_table_query)
        print("Family Meetings table created")
        
        # Create family_meeting_attendees table
        family_meeting_attendees_table_query = """
        CREATE TABLE family_meeting_attendees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            family_meeting_id INT NOT NULL,
            user_id INT NOT NULL,
            full_name VARCHAR(100) NOT NULL,
            relationship VARCHAR(100) NOT NULL,
            family_side VARCHAR(20),
            is_confirmed BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (family_meeting_id) REFERENCES family_meetings(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(family_meeting_attendees_table_query)
        print("Family Meeting Attendees table created")
        
        # Create subscriptions table
        subscriptions_table_query = """
        CREATE TABLE subscriptions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            plan_type VARCHAR(50),
            start_date DATETIME NOT NULL,
            end_date DATETIME NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(subscriptions_table_query)
        print("Subscriptions table created")
        
        # Create bookings table
        bookings_table_query = """
        CREATE TABLE bookings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            family_meeting_id INT NOT NULL,
            venue_name VARCHAR(200) NOT NULL,
            booking_date DATETIME NOT NULL,
            total_cost INT,
            deposit_paid INT,
            status VARCHAR(20) DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (family_meeting_id) REFERENCES family_meetings(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(bookings_table_query)
        print("Bookings table created")
        
        # Create weddings table
        weddings_table_query = """
        CREATE TABLE weddings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            match_id INT NOT NULL,
            muhurat_date DATETIME,
            muhurat_location VARCHAR(200),
            is_confirmed BOOLEAN DEFAULT FALSE,
            confirmation_date DATETIME,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (match_id) REFERENCES matches(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(weddings_table_query)
        print("Weddings table created")
        
        # Create muhurat_consultations table
        muhurat_consultations_table_query = """
        CREATE TABLE muhurat_consultations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            wedding_id INT NOT NULL,
            groom_dob DATETIME NOT NULL,
            groom_time_of_birth VARCHAR(20),
            groom_place_of_birth VARCHAR(100),
            bride_dob DATETIME NOT NULL,
            bride_time_of_birth VARCHAR(20),
            bride_place_of_birth VARCHAR(100),
            questions TEXT,
            consultation_date DATETIME,
            astrologer_id INT,
            status VARCHAR(20) DEFAULT 'PENDING',
            cost INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (wedding_id) REFERENCES weddings(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(muhurat_consultations_table_query)
        print("Muhurat Consultations table created")
        
        # Create calendar_dates table
        calendar_dates_table_query = """
        CREATE TABLE calendar_dates (
            id INT AUTO_INCREMENT PRIMARY KEY,
            date DATETIME NOT NULL UNIQUE,
            auspiciousness_score INT,
            nakshatra VARCHAR(50),
            tithi VARCHAR(50),
            is_auspicious BOOLEAN DEFAULT TRUE,
            inauspicious_periods TEXT,
            recommendations TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(calendar_dates_table_query)
        print("Calendar Dates table created")
        
        # Create vendors table
        vendors_table_query = """
        CREATE TABLE vendors (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(200) NOT NULL,
            category VARCHAR(100) NOT NULL,
            location VARCHAR(200),
            city VARCHAR(100),
            area VARCHAR(100),
            capacity_min INT,
            capacity_max INT,
            rating INT,
            review_count INT DEFAULT 0,
            photo_gallery TEXT,
            virtual_tour_url VARCHAR(500),
            description TEXT,
            is_verified BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(vendors_table_query)
        print("Vendors table created")
        
        # Create vendor_packages table
        vendor_packages_table_query = """
        CREATE TABLE vendor_packages (
            id INT AUTO_INCREMENT PRIMARY KEY,
            vendor_id INT NOT NULL,
            name VARCHAR(200) NOT NULL,
            description TEXT,
            price INT,
            guest_count_min INT,
            guest_count_max INT,
            included_services TEXT,
            duration VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (vendor_id) REFERENCES vendors(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(vendor_packages_table_query)
        print("Vendor Packages table created")
        
        # Create vendor_bookings table
        vendor_bookings_table_query = """
        CREATE TABLE vendor_bookings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            wedding_id INT NOT NULL,
            vendor_id INT NOT NULL,
            package_id INT NOT NULL,
            booking_date DATETIME NOT NULL,
            guest_count INT,
            total_cost INT,
            advance_paid INT,
            advance_payment_date DATETIME,
            balance_due_date DATETIME,
            balance_paid INT DEFAULT 0,
            balance_payment_date DATETIME,
            status VARCHAR(20) DEFAULT 'PENDING',
            cancellation_reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (wedding_id) REFERENCES weddings(id) ON DELETE CASCADE,
            FOREIGN KEY (vendor_id) REFERENCES vendors(id) ON DELETE CASCADE,
            FOREIGN KEY (package_id) REFERENCES vendor_packages(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(vendor_bookings_table_query)
        print("Vendor Bookings table created")
        
        # Create vendor_chats table
        vendor_chats_table_query = """
        CREATE TABLE vendor_chats (
            id INT AUTO_INCREMENT PRIMARY KEY,
            booking_id INT NOT NULL,
            user_id INT NOT NULL,
            vendor_id INT NOT NULL,
            message TEXT NOT NULL,
            is_from_user BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (booking_id) REFERENCES vendor_bookings(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (vendor_id) REFERENCES vendors(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(vendor_chats_table_query)
        print("Vendor Chats table created")
        
        # Create quotes table
        quotes_table_query = """
        CREATE TABLE quotes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            wedding_id INT NOT NULL,
            vendor_id INT NOT NULL,
            guest_count INT,
            custom_requirements TEXT,
            status VARCHAR(20) DEFAULT 'PENDING',
            response_message TEXT,
            response_date DATETIME,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (wedding_id) REFERENCES weddings(id) ON DELETE CASCADE,
            FOREIGN KEY (vendor_id) REFERENCES vendors(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(quotes_table_query)
        print("Quotes table created")
        
        # Create reviews table
        reviews_table_query = """
        CREATE TABLE reviews (
            id INT AUTO_INCREMENT PRIMARY KEY,
            booking_id INT NOT NULL,
            user_id INT NOT NULL,
            vendor_id INT NOT NULL,
            rating INT,
            review_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (booking_id) REFERENCES vendor_bookings(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (vendor_id) REFERENCES vendors(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(reviews_table_query)
        print("Reviews table created")
        
        # Create user_subscriptions table
        user_subscriptions_table_query = """
        CREATE TABLE user_subscriptions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            plan_type VARCHAR(20) NOT NULL,
            start_date DATETIME NOT NULL,
            end_date DATETIME NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            auto_renew BOOLEAN DEFAULT FALSE,
            billing_cycle VARCHAR(20),
            amount INT,
            currency VARCHAR(3) DEFAULT 'INR',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(user_subscriptions_table_query)
        print("User Subscriptions table created")
        
        # Create payment_orders table
        payment_orders_table_query = """
        CREATE TABLE payment_orders (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            subscription_id INT,
            order_id VARCHAR(100) UNIQUE NOT NULL,
            amount INT NOT NULL,
            currency VARCHAR(3) DEFAULT 'INR',
            status VARCHAR(20) DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (subscription_id) REFERENCES user_subscriptions(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(payment_orders_table_query)
        print("Payment Orders table created")
        
        # Create transactions table
        transactions_table_query = """
        CREATE TABLE transactions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            subscription_id INT,
            payment_order_id INT,
            transaction_id VARCHAR(100) UNIQUE,
            amount INT NOT NULL,
            currency VARCHAR(3) DEFAULT 'INR',
            status VARCHAR(20) DEFAULT 'PENDING',
            payment_method VARCHAR(50),
            gateway_response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (subscription_id) REFERENCES user_subscriptions(id) ON DELETE CASCADE,
            FOREIGN KEY (payment_order_id) REFERENCES payment_orders(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(transactions_table_query)
        print("Transactions table created")
        
        # Create refunds table
        refunds_table_query = """
        CREATE TABLE refunds (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            transaction_id INT NOT NULL,
            amount INT NOT NULL,
            currency VARCHAR(3) DEFAULT 'INR',
            status VARCHAR(20) DEFAULT 'PENDING',
            reason TEXT,
            refund_id VARCHAR(100),
            processed_at DATETIME,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(refunds_table_query)
        print("Refunds table created")
        
        # Create admins table
        admins_table_query = """
        CREATE TABLE admins (
            id INT AUTO_INCREMENT PRIMARY KEY,
            email VARCHAR(100) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            full_name VARCHAR(100) NOT NULL,
            is_super_admin BOOLEAN DEFAULT FALSE,
            last_login DATETIME,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(admins_table_query)
        print("Admins table created")
        
        # Create notification_settings table
        notification_settings_table_query = """
        CREATE TABLE notification_settings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT UNIQUE NOT NULL,
            push_enabled BOOLEAN DEFAULT TRUE,
            email_enabled BOOLEAN DEFAULT TRUE,
            sms_enabled BOOLEAN DEFAULT TRUE,
            matches_enabled BOOLEAN DEFAULT TRUE,
            messages_enabled BOOLEAN DEFAULT TRUE,
            meetings_enabled BOOLEAN DEFAULT TRUE,
            likes_enabled BOOLEAN DEFAULT TRUE,
            marketing_enabled BOOLEAN DEFAULT TRUE,
            quiet_hours_enabled BOOLEAN DEFAULT TRUE,
            quiet_hours_start VARCHAR(5) DEFAULT '22:00',
            quiet_hours_end VARCHAR(5) DEFAULT '08:00',
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(notification_settings_table_query)
        print("Notification Settings table created")
        
        # Create fcm_tokens table
        fcm_tokens_table_query = """
        CREATE TABLE fcm_tokens (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            token VARCHAR(500) UNIQUE NOT NULL,
            device_type VARCHAR(50),
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(fcm_tokens_table_query)
        print("FCM Tokens table created")
        
        # Create blocked_users table
        blocked_users_table_query = """
        CREATE TABLE blocked_users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            blocked_by_user_id INT NOT NULL,
            reason VARCHAR(200),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (blocked_by_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(blocked_users_table_query)
        print("Blocked Users table created")
        
        # Create fraud_reports table
        fraud_reports_table_query = """
        CREATE TABLE fraud_reports (
            id INT AUTO_INCREMENT PRIMARY KEY,
            reporter_user_id INT NOT NULL,
            reported_user_id INT NOT NULL,
            reason VARCHAR(50),
            details TEXT,
            status VARCHAR(20) DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resolved_at TIMESTAMP NULL,
            FOREIGN KEY (reporter_user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (reported_user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(fraud_reports_table_query)
        print("Fraud Reports table created")
        
        connection.commit()
        connection.close()
        
        print("All tables recreated successfully!")
        
    except Error as e:
        print(f"Error resetting database: {e}")

if __name__ == "__main__":
    reset_database()