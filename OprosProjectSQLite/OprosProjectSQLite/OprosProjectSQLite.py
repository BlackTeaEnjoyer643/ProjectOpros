import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_name='OprosDataBase.db'):
        self.db_name = db_name
    
    # 1) Check if database exists
    def database_exists(self):
        return os.path.exists(self.db_name)
    
    # 2) Get all tables
    def get_all_tables(self):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            conn.close()
            return [table[0] for table in tables]
        except Exception as e:
            print(f"Error getting tables: {e}")
            return []
    
    # 3) Get table contents
    def get_table_contents(self, table_name):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            conn.close()
            return rows
        except Exception as e:
            print(f"Error getting data: {e}")
            return []
    
    # 4) Get password by username
    def get_password_by_username(self, username):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute("SELECT COUNT(*) FROM Users WHERE username = ?", (username,))
            count = cursor.fetchone()[0]
            
            if count == 0:
                print(f"User '{username}' not found")
                conn.close()
                return None
            
            # Get password
            cursor.execute("SELECT password FROM Users WHERE username = ?", (username,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return result[0]
            else:
                return None
        except Exception as e:
            print(f"Error getting password: {e}")
            return None
    
    # 5) Get max id functions
    def get_max_users_id(self):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(id) FROM Users")
            result = cursor.fetchone()
            conn.close()
            if result and result[0] is not None:
                return result[0]
            else:
                return 0
        except Exception as e:
            print(f"Error getting max Users id: {e}")
            return 0
    
    def get_max_tasks_id(self):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(id) FROM Tasks")
            result = cursor.fetchone()
            conn.close()
            if result and result[0] is not None:
                return result[0]
            else:
                return 0
        except Exception as e:
            print(f"Error getting max Tasks id: {e}")
            return 0
    
    def get_max_answers_id(self):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(id) FROM Answers")
            result = cursor.fetchone()
            conn.close()
            if result and result[0] is not None:
                return result[0]
            else:
                return 0
        except Exception as e:
            print(f"Error getting max Answers id: {e}")
            return 0
    
    # 7) Update user credentials
    def update_user_credentials(self, old_username, new_username, old_password, new_password):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Check old user
            cursor.execute("SELECT COUNT(*) FROM Users WHERE username = ? AND password = ?", 
                          (old_username, old_password))
            count = cursor.fetchone()[0]
            
            if count == 0:
                print("User not found or password incorrect")
                conn.close()
                return False
            
            # Check new username
            cursor.execute("SELECT COUNT(*) FROM Users WHERE username = ?", (new_username,))
            count_new = cursor.fetchone()[0]
            
            if count_new > 0 and new_username != old_username:
                print(f"Username '{new_username}' already taken")
                conn.close()
                return False
            
            # Update
            cursor.execute("UPDATE Users SET username = ?, password = ? WHERE username = ? AND password = ?", 
                          (new_username, new_password, old_username, old_password))
            conn.commit()
            conn.close()
            print("User data updated")
            return True
        except Exception as e:
            print(f"Error updating user: {e}")
            return False
    
    # 9) Count user results
    def count_user_results(self, task_name, username):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # User ID
            cursor.execute("SELECT id FROM Users WHERE username = ?", (username,))
            user_result = cursor.fetchone()
            
            if not user_result:
                print(f"User '{username}' not found")
                conn.close()
                return 0
            
            user_id = user_result[0]
            
            # Task ID
            cursor.execute("SELECT id FROM Tasks WHERE task_name = ?", (task_name,))
            task_result = cursor.fetchone()
            
            if not task_result:
                print(f"Task '{task_name}' not found")
                conn.close()
                return 0
            
            task_id = task_result[0]
            
            # Results
            cursor.execute("SELECT result FROM Answers WHERE username_id = ? AND task_id = ?", 
                          (user_id, task_id))
            results = cursor.fetchall()
            
            if not results:
                print("No answers found")
                conn.close()
                return 0
            
            # Count correct
            correct = 0
            for result in results:
                if result[0]:
                    correct += 1
            
            conn.close()
            print(f"Correct answers: {correct} out of {len(results)}")
            return correct
        except Exception as e:
            print(f"Error counting results: {e}")
            return 0
    
    # 10) Create new profile
    def create_new_profile(self, username, password):
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Check if exists
            cursor.execute("SELECT COUNT(*) FROM Users WHERE username = ?", (username,))
            count = cursor.fetchone()[0]
            
            if count > 0:
                print(f"User '{username}' already exists")
                conn.close()
                return False
            
            # Create
            cursor.execute("INSERT INTO Users (username, password) VALUES (?, ?)", 
                          (username, password))
            conn.commit()
            conn.close()
            print(f"User '{username}' created")
            return True
        except Exception as e:
            print(f"Error creating user: {e}")
            return False

    # 11) Create test data
    def create_test_data(self):
        """Create test data for all tables (3 records per table)"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Start transaction for atomicity
            cursor.execute("BEGIN TRANSACTION")
            
            # Clear tables before creating test data
            cursor.execute("DELETE FROM Answers")
            cursor.execute("DELETE FROM Tasks")
            cursor.execute("DELETE FROM Users")
            
            # 1. Create test users (Users)
            users_data = [
                ('alex_ivanov', 'password123'),
                ('maria_petrova', 'securePass!'),
                ('admin', 'admin123')
            ]
            
            cursor.executemany(
                "INSERT INTO Users (username, password) VALUES (?, ?)",
                users_data
            )
            
            # Get IDs of created users
            cursor.execute("SELECT id, username FROM Users ORDER BY id")
            user_records = cursor.fetchall()
            
            # 2. Create test tasks (Tasks)
            tasks_data = [
                ('Mathematics', 'Fraction Addition', 'A,B,C', 'Add fractions 1/2 + 1/3', 1),
                ('Physics', "Newton's Laws", 'B,D,A', 'State Newton\'s first law', 2),
                ('Programming', 'Python Basics', 'C,A,B', 'What is a list in Python?', 3)
            ]
            
            cursor.executemany(
                "INSERT INTO Tasks (task_theme, task_name, true_answers, task_text, task_number) VALUES (?, ?, ?, ?, ?)",
                tasks_data
            )
            
            # Get IDs of created tasks
            cursor.execute("SELECT id, task_name FROM Tasks ORDER BY id")
            task_records = cursor.fetchall()
            
            # 3. Create test answers (Answers) considering relationships
            # Distribute answers so each user answers each task
            answers_data = []
            
            for user in user_records:
                user_id = user[0]
                username = user[1]
                
                for task in task_records:
                    task_id = task[0]
                    task_name = task[1]
                    
                    # Generate different answers for different combinations
                    if username == 'alex_ivanov':
                        if 'Fraction' in task_name:
                            answers_of_user = 'A,B'
                            result = False  # Incorrect answer
                        elif "Newton's" in task_name:
                            answers_of_user = 'B,D,A'
                            result = True   # Correct answer
                        else:
                            answers_of_user = 'C,B'
                            result = False
                    
                    elif username == 'maria_petrova':
                        if 'Fraction' in task_name:
                            answers_of_user = 'A,B,C'
                            result = True
                        elif "Newton's" in task_name:
                            answers_of_user = 'B,D'
                            result = False
                        else:
                            answers_of_user = 'C,A,B'
                            result = True
                    
                    else:  # admin
                        if 'Fraction' in task_name:
                            answers_of_user = 'A,B,C'
                            result = True
                        elif "Newton's" in task_name:
                            answers_of_user = 'B,D,A'
                            result = True
                        else:
                            answers_of_user = 'C,A,B'
                            result = True
                    
                    answers_data.append((user_id, task_id, answers_of_user, result))
            
            # Insert answers
            cursor.executemany(
                """INSERT INTO Answers (username_id, task_id, answers_of_user, result) 
                   VALUES (?, ?, ?, ?)""",
                answers_data
            )
            
            # Commit changes
            conn.commit()
            conn.close()
            
            print("Test data created successfully:")
            print(f"  - Users: {len(users_data)}")
            print(f"  - Tasks: {len(tasks_data)}")
            print(f"  - Answers: {len(answers_data)}")
            return True
            
        except sqlite3.IntegrityError as e:
            print(f"Data integrity error: {e}")
            conn.rollback()
            conn.close()
            return False
        except Exception as e:
            print(f"Error creating test data: {e}")
            conn.rollback()
            conn.close()
            return False

    # 11) Delete test data
    def clear_all_data(self):
        """Delete all data from all tables (database cleanup)"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Disable foreign keys for safe deletion
            cursor.execute("PRAGMA foreign_keys = OFF")
            
            # Delete data from each table in correct order considering dependencies
            delete_order = ['Answers', 'Tasks', 'Users']
            
            for table in delete_order:
                cursor.execute(f"DELETE FROM {table}")
                print(f"Data deleted from table: {table}")
            
            # Reset autoincrement counters
            cursor.execute("DELETE FROM sqlite_sequence")
            
            # Re-enable foreign keys
            cursor.execute("PRAGMA foreign_keys = ON")
            
            conn.commit()
            conn.close()
            
            print("All data successfully deleted from database")
            return True
            
        except Exception as e:
            print(f"Error deleting data: {e}")
            return False

# Test the functions (без создания базы данных)
# Create database manager
db = DatabaseManager('OprosDataBase.db')
    
# Check if database exists
print(f"Database exists: {db.database_exists()}")
    
# Проверка работы с существующей базой (если она есть)
if db.database_exists():
    print("\nTesting with existing database...")
    #Create test data
    print("Creating test data...")
    db.create_test_data()
        
    # Show created data
    tables = db.get_all_tables()
    for table in tables:
        print(f"\n{table} table:")
        contents = db.get_table_contents(table)
        for row in contents:
            print(f"  {row}")

    # Get list of tables
    tables = db.get_all_tables()
    print(f"Tables in database: {tables}")
        
    # Get max IDs
    print("\nGetting max IDs...")
    print(f"Max ID in Users: {db.get_max_users_id()}")
    print(f"Max ID in Tasks: {db.get_max_tasks_id()}")
    print(f"Max ID in Answers: {db.get_max_answers_id()}")
        
    # Get contents of tables if they exist
    for table in tables:
        print(f"\n{table} table contents (first 3 rows):")
        contents = db.get_table_contents(table)
        for i, row in enumerate(contents[:3]):
            print(f"  Row {i+1}: {row}")
        
    # Test get_password_by_username if Users table exists
    if 'Users' in tables:
        users = db.get_table_contents('Users')
        if users:
            first_username = users[0][1] if len(users[0]) > 1 else ""
            if first_username:
                password = db.get_password_by_username(first_username)
                print(f"\nPassword for {first_username}: {'[found]' if password else '[not found]'}")
    
    # Test update_user_credentials (нужно реальные данные для теста)
    print("\nNote: To test update_user_credentials(), count_user_results(), and create_new_profile()\nyou need real existing data in the database.")
    # Clear data
    print("\nClearing all data...")
    db.clear_all_data()
        
else:
    print("\nDatabase does not exist. Cannot test functions that require existing database.")
    print("Note: All functions require pre-existing database with proper schema.")