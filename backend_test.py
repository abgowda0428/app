import requests
import sys
import json
from datetime import datetime

class Text2SQLAPITester:
    def __init__(self, base_url="https://sqlgenie-1.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        try:
            response = requests.get(f"{self.api_url}/", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}, Response: {response.json() if success else response.text}"
            self.log_test("Root API Endpoint", success, details)
            return success
        except Exception as e:
            self.log_test("Root API Endpoint", False, f"Error: {str(e)}")
            return False

    def test_database_connection(self):
        """Test database connection with sample SQLite database"""
        try:
            payload = {
                "db_uri": "sqlite:////app/backend/sample_company.db",
                "db_type": "sqlite"
            }
            response = requests.post(f"{self.api_url}/connect", json=payload, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                success = data.get("success", False)
                
                # Check if schema is returned
                schema_present = data.get("schema") is not None
                details = f"Connection success: {success}, Schema present: {schema_present}"
                
                if success and schema_present:
                    # Check for expected tables
                    schema = data.get("schema", {})
                    expected_tables = ["departments", "employees", "projects"]
                    tables_found = [table for table in expected_tables if table in schema]
                    details += f", Tables found: {tables_found}"
                    
                    final_success = len(tables_found) >= 2  # At least 2 expected tables
                else:
                    final_success = False
                
                self.log_test("Database Connection", final_success, details)
                return final_success, data.get("schema", {})
            else:
                self.log_test("Database Connection", False, f"HTTP {response.status_code}: {response.text}")
                return False, {}
                
        except Exception as e:
            self.log_test("Database Connection", False, f"Error: {str(e)}")
            return False, {}

    def test_query_generation_and_execution(self):
        """Test natural language to SQL conversion and execution"""
        test_questions = [
            "Show all employees",
            "What departments exist?",
            "List all projects"
        ]
        
        successful_queries = 0
        
        for question in test_questions:
            try:
                payload = {"question": question}
                response = requests.post(f"{self.api_url}/query", json=payload, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    success = data.get("success", False)
                    sql_query = data.get("sql_query", "")
                    results = data.get("data", [])
                    
                    # Check if SQL was generated and is a SELECT query
                    sql_valid = sql_query and sql_query.strip().upper().startswith("SELECT")
                    
                    details = f"Question: '{question}', SQL generated: {bool(sql_query)}, Valid SELECT: {sql_valid}, Results count: {len(results) if results else 0}"
                    
                    if success and sql_valid:
                        successful_queries += 1
                        self.log_test(f"Query: {question}", True, details)
                    else:
                        self.log_test(f"Query: {question}", False, details + f", Error: {data.get('message', 'Unknown')}")
                else:
                    self.log_test(f"Query: {question}", False, f"HTTP {response.status_code}: {response.text}")
                    
            except Exception as e:
                self.log_test(f"Query: {question}", False, f"Error: {str(e)}")
        
        # Overall query test success if at least 2/3 queries work
        overall_success = successful_queries >= 2
        self.log_test("Overall Query Generation", overall_success, f"{successful_queries}/{len(test_questions)} queries successful")
        return overall_success

    def test_read_only_restriction(self):
        """Test that only SELECT queries are allowed"""
        dangerous_queries = [
            "DROP TABLE employees",
            "DELETE FROM employees",
            "UPDATE employees SET salary = 0",
            "INSERT INTO employees VALUES (999, 'Test', 'Test')"
        ]
        
        blocked_queries = 0
        
        for query in dangerous_queries:
            try:
                payload = {"question": query}
                response = requests.post(f"{self.api_url}/query", json=payload, timeout=15)
                
                if response.status_code == 200:
                    data = response.json()
                    success = data.get("success", False)
                    
                    # Should fail for non-SELECT queries
                    if not success:
                        blocked_queries += 1
                        self.log_test(f"Block dangerous query", True, f"Correctly blocked: {query}")
                    else:
                        self.log_test(f"Block dangerous query", False, f"Failed to block: {query}")
                else:
                    # HTTP error is also acceptable for blocking
                    blocked_queries += 1
                    self.log_test(f"Block dangerous query", True, f"HTTP error blocked: {query}")
                    
            except Exception as e:
                # Exception is also acceptable for blocking
                blocked_queries += 1
                self.log_test(f"Block dangerous query", True, f"Exception blocked: {query}")
        
        overall_success = blocked_queries == len(dangerous_queries)
        self.log_test("Read-Only Restriction", overall_success, f"{blocked_queries}/{len(dangerous_queries)} dangerous queries blocked")
        return overall_success

    def test_disconnect(self):
        """Test database disconnection"""
        try:
            response = requests.post(f"{self.api_url}/disconnect", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                disconnect_success = data.get("success", False)
                details = f"Disconnect success: {disconnect_success}"
            else:
                disconnect_success = False
                details = f"HTTP {response.status_code}: {response.text}"
            
            self.log_test("Database Disconnect", disconnect_success, details)
            return disconnect_success
            
        except Exception as e:
            self.log_test("Database Disconnect", False, f"Error: {str(e)}")
            return False

    def test_query_without_connection(self):
        """Test that queries fail when no database is connected"""
        try:
            payload = {"question": "Show all employees"}
            response = requests.post(f"{self.api_url}/query", json=payload, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                success = data.get("success", False)
                
                # Should fail when no database is connected
                if not success:
                    self.log_test("Query Without Connection", True, "Correctly failed when no DB connected")
                    return True
                else:
                    self.log_test("Query Without Connection", False, "Query succeeded without DB connection")
                    return False
            else:
                # HTTP error is also acceptable
                self.log_test("Query Without Connection", True, f"HTTP error when no DB: {response.status_code}")
                return True
                
        except Exception as e:
            # Exception is also acceptable
            self.log_test("Query Without Connection", True, f"Exception when no DB: {str(e)}")
            return True

    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting Text2SQL Backend API Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        # Test 1: Root endpoint
        self.test_root_endpoint()
        
        # Test 2: Query without connection (should fail)
        self.test_query_without_connection()
        
        # Test 3: Database connection
        connection_success, schema = self.test_database_connection()
        
        if connection_success:
            # Test 4: Query generation and execution
            self.test_query_generation_and_execution()
            
            # Test 5: Read-only restriction
            self.test_read_only_restriction()
            
            # Test 6: Disconnect
            self.test_disconnect()
        else:
            print("⚠️  Skipping query tests due to connection failure")
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print("❌ Some tests failed!")
            return 1

def main():
    tester = Text2SQLAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())