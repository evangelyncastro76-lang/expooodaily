#!/usr/bin/env python3
"""
Backend Testing Suite for DailyPath Support System
Testing the complete support ticket workflow as requested
"""

import requests
import json
import time
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = "https://dailypath-app.preview.emergentagent.com/api"

class SupportSystemTester:
    def __init__(self):
        self.session = requests.Session()
        self.user_token = None
        self.admin_token = None
        self.test_ticket_id = None
        self.test_results = []
        
    def log_result(self, test_name, success, message, details=None):
        """Log test result"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "details": details or {}
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name} - {message}")
        if details:
            print(f"   Details: {details}")
    
    def test_user_login(self):
        """Test user login with provided credentials"""
        try:
            # Try to login with provided test user
            login_data = {
                "email": "testuser011837@example.com",
                "password": "testpassword123"
            }
            
            response = self.session.post(f"{BACKEND_URL}/auth/login", json=login_data)
            
            if response.status_code == 200:
                data = response.json()
                self.user_token = data.get("token")
                self.log_result(
                    "User Login", 
                    True, 
                    "Successfully logged in as test user",
                    {"user_email": login_data["email"], "user_role": data.get("user", {}).get("role")}
                )
                return True
            else:
                # Try to create user with a unique email
                return self.create_test_user()
                
        except Exception as e:
            self.log_result("User Login", False, f"Exception during login: {str(e)}")
            return False
    
    def create_test_user(self):
        """Create test user if doesn't exist"""
        try:
            # Use a unique timestamp-based email to avoid conflicts
            import time
            timestamp = int(time.time())
            user_data = {
                "name": "Test User Support",
                "email": f"testsupport{timestamp}@example.com",
                "password": "testpassword123",
                "role": "user"
            }
            
            response = self.session.post(f"{BACKEND_URL}/auth/register", json=user_data)
            
            if response.status_code == 200:
                data = response.json()
                self.user_token = data.get("token")
                self.log_result(
                    "User Registration", 
                    True, 
                    "Successfully created and logged in test user",
                    {"user_email": user_data["email"]}
                )
                return True
            else:
                self.log_result(
                    "User Registration", 
                    False, 
                    f"Registration failed with status {response.status_code}",
                    {"response": response.text}
                )
                return False
                
        except Exception as e:
            self.log_result("User Registration", False, f"Exception during registration: {str(e)}")
            return False
    
    def test_admin_login(self):
        """Test admin login"""
        try:
            login_data = {
                "email": "admin@test.com",
                "password": "admin123"
            }
            
            response = self.session.post(f"{BACKEND_URL}/auth/login", json=login_data)
            
            if response.status_code == 200:
                data = response.json()
                self.admin_token = data.get("token")
                user_role = data.get("user", {}).get("role")
                
                if user_role == "admin":
                    self.log_result(
                        "Admin Login", 
                        True, 
                        "Successfully logged in as admin",
                        {"admin_email": login_data["email"]}
                    )
                    return True
                else:
                    self.log_result(
                        "Admin Login", 
                        False, 
                        f"User logged in but role is '{user_role}', not 'admin'"
                    )
                    return False
            else:
                self.log_result(
                    "Admin Login", 
                    False, 
                    f"Admin login failed with status {response.status_code}",
                    {"response": response.text}
                )
                return False
                
        except Exception as e:
            self.log_result("Admin Login", False, f"Exception during admin login: {str(e)}")
            return False
    
    def test_create_support_ticket(self):
        """Test creating a support ticket as user"""
        try:
            if not self.user_token:
                self.log_result("Create Support Ticket", False, "No user token available")
                return False
            
            headers = {"Authorization": f"Bearer {self.user_token}"}
            ticket_data = {
                "subject": "Test de Respuesta Admin",
                "message": "¿Pueden ayudarme con este test?",
                "category": "general",
                "priority": "medium"
            }
            
            response = self.session.post(
                f"{BACKEND_URL}/support/tickets", 
                json=ticket_data, 
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                ticket = data.get("ticket", {})
                self.test_ticket_id = ticket.get("id")
                
                self.log_result(
                    "Create Support Ticket", 
                    True, 
                    "Successfully created support ticket",
                    {
                        "ticket_id": self.test_ticket_id,
                        "subject": ticket.get("subject"),
                        "status": ticket.get("status")
                    }
                )
                return True
            else:
                self.log_result(
                    "Create Support Ticket", 
                    False, 
                    f"Failed to create ticket with status {response.status_code}",
                    {"response": response.text}
                )
                return False
                
        except Exception as e:
            self.log_result("Create Support Ticket", False, f"Exception creating ticket: {str(e)}")
            return False
    
    def test_admin_view_tickets(self):
        """Test admin viewing all tickets"""
        try:
            if not self.admin_token:
                self.log_result("Admin View Tickets", False, "No admin token available")
                return False
            
            headers = {"Authorization": f"Bearer {self.admin_token}"}
            response = self.session.get(f"{BACKEND_URL}/admin/support/tickets", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                tickets = data.get("tickets", [])
                
                # Find our test ticket
                test_ticket = None
                for ticket in tickets:
                    if ticket.get("id") == self.test_ticket_id:
                        test_ticket = ticket
                        break
                
                if test_ticket:
                    self.log_result(
                        "Admin View Tickets", 
                        True, 
                        f"Admin can see test ticket among {len(tickets)} total tickets",
                        {
                            "total_tickets": len(tickets),
                            "test_ticket_found": True,
                            "test_ticket_status": test_ticket.get("status")
                        }
                    )
                    return True
                else:
                    self.log_result(
                        "Admin View Tickets", 
                        False, 
                        f"Test ticket not found among {len(tickets)} tickets"
                    )
                    return False
            else:
                self.log_result(
                    "Admin View Tickets", 
                    False, 
                    f"Failed to get tickets with status {response.status_code}",
                    {"response": response.text}
                )
                return False
                
        except Exception as e:
            self.log_result("Admin View Tickets", False, f"Exception viewing tickets: {str(e)}")
            return False
    
    def test_admin_respond_to_ticket(self):
        """Test admin responding to ticket"""
        try:
            if not self.admin_token or not self.test_ticket_id:
                self.log_result("Admin Respond to Ticket", False, "Missing admin token or ticket ID")
                return False
            
            headers = {"Authorization": f"Bearer {self.admin_token}"}
            response_data = {
                "admin_response": "¡Hola! Esta es una respuesta de prueba del administrador. Tu problema está resuelto.",
                "status": "resolved"
            }
            
            response = self.session.put(
                f"{BACKEND_URL}/admin/support/tickets/{self.test_ticket_id}",
                json=response_data,
                headers=headers
            )
            
            if response.status_code == 200:
                self.log_result(
                    "Admin Respond to Ticket", 
                    True, 
                    "Admin successfully responded to ticket",
                    {
                        "ticket_id": self.test_ticket_id,
                        "new_status": response_data["status"],
                        "response_length": len(response_data["admin_response"])
                    }
                )
                return True
            else:
                self.log_result(
                    "Admin Respond to Ticket", 
                    False, 
                    f"Failed to respond with status {response.status_code}",
                    {"response": response.text}
                )
                return False
                
        except Exception as e:
            self.log_result("Admin Respond to Ticket", False, f"Exception responding to ticket: {str(e)}")
            return False
    
    def test_user_view_response(self):
        """Test user viewing admin response"""
        try:
            if not self.user_token:
                self.log_result("User View Response", False, "No user token available")
                return False
            
            headers = {"Authorization": f"Bearer {self.user_token}"}
            response = self.session.get(f"{BACKEND_URL}/support/tickets", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                tickets = data.get("tickets", [])
                
                # Find our test ticket
                test_ticket = None
                for ticket in tickets:
                    if ticket.get("id") == self.test_ticket_id:
                        test_ticket = ticket
                        break
                
                if test_ticket:
                    admin_response = test_ticket.get("admin_response", "")
                    status = test_ticket.get("status", "")
                    
                    has_response = bool(admin_response.strip())
                    is_resolved = status == "resolved"
                    
                    if has_response and is_resolved:
                        self.log_result(
                            "User View Response", 
                            True, 
                            "User can see admin response and resolved status",
                            {
                                "ticket_id": self.test_ticket_id,
                                "status": status,
                                "has_admin_response": has_response,
                                "response_preview": admin_response[:50] + "..." if len(admin_response) > 50 else admin_response
                            }
                        )
                        return True
                    else:
                        self.log_result(
                            "User View Response", 
                            False, 
                            f"Response incomplete - has_response: {has_response}, is_resolved: {is_resolved}",
                            {
                                "admin_response": admin_response,
                                "status": status
                            }
                        )
                        return False
                else:
                    self.log_result(
                        "User View Response", 
                        False, 
                        f"Test ticket not found in user's tickets"
                    )
                    return False
            else:
                self.log_result(
                    "User View Response", 
                    False, 
                    f"Failed to get user tickets with status {response.status_code}",
                    {"response": response.text}
                )
                return False
                
        except Exception as e:
            self.log_result("User View Response", False, f"Exception viewing response: {str(e)}")
            return False
    
    def test_response_indicator(self):
        """Test that response indicator shows properly"""
        try:
            if not self.user_token:
                self.log_result("Response Indicator", False, "No user token available")
                return False
            
            headers = {"Authorization": f"Bearer {self.user_token}"}
            response = self.session.get(f"{BACKEND_URL}/support/tickets", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                tickets = data.get("tickets", [])
                
                # Check if any tickets have responses
                tickets_with_responses = 0
                for ticket in tickets:
                    if ticket.get("admin_response", "").strip():
                        tickets_with_responses += 1
                
                if tickets_with_responses > 0:
                    self.log_result(
                        "Response Indicator", 
                        True, 
                        f"Found {tickets_with_responses} tickets with admin responses",
                        {
                            "total_tickets": len(tickets),
                            "tickets_with_responses": tickets_with_responses
                        }
                    )
                    return True
                else:
                    self.log_result(
                        "Response Indicator", 
                        False, 
                        "No tickets found with admin responses"
                    )
                    return False
            else:
                self.log_result(
                    "Response Indicator", 
                    False, 
                    f"Failed to check response indicator with status {response.status_code}"
                )
                return False
                
        except Exception as e:
            self.log_result("Response Indicator", False, f"Exception checking response indicator: {str(e)}")
            return False
    
    def run_complete_support_test(self):
        """Run the complete support system test workflow"""
        print("🚀 Starting DailyPath Support System Test")
        print("=" * 60)
        
        # Step 1: User login
        if not self.test_user_login():
            print("❌ Cannot proceed without user login")
            return False
        
        # Step 2: Admin login
        if not self.test_admin_login():
            print("❌ Cannot proceed without admin login")
            return False
        
        # Step 3: Create support ticket as user
        if not self.test_create_support_ticket():
            print("❌ Cannot proceed without creating ticket")
            return False
        
        # Small delay to ensure ticket is saved
        time.sleep(1)
        
        # Step 4: Admin views tickets
        if not self.test_admin_view_tickets():
            print("❌ Admin cannot see tickets")
            return False
        
        # Step 5: Admin responds to ticket
        if not self.test_admin_respond_to_ticket():
            print("❌ Admin cannot respond to ticket")
            return False
        
        # Small delay to ensure response is saved
        time.sleep(1)
        
        # Step 6: User views response
        if not self.test_user_view_response():
            print("❌ User cannot see admin response")
            return False
        
        # Step 7: Check response indicator
        self.test_response_indicator()
        
        return True
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 SUPPORT SYSTEM TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✅")
        print(f"Failed: {failed_tests} ❌")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        if failed_tests > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['message']}")
        
        print("\n🎯 WORKFLOW COMPLETION:")
        workflow_steps = [
            "User Login",
            "Admin Login", 
            "Create Support Ticket",
            "Admin View Tickets",
            "Admin Respond to Ticket",
            "User View Response"
        ]
        
        for step in workflow_steps:
            result = next((r for r in self.test_results if r["test"] == step), None)
            if result:
                status = "✅" if result["success"] else "❌"
                print(f"  {status} {step}")
            else:
                print(f"  ⚪ {step} (not tested)")

def main():
    """Main test execution"""
    tester = SupportSystemTester()
    
    try:
        success = tester.run_complete_support_test()
        tester.print_summary()
        
        if success:
            print("\n🎉 SUPPORT SYSTEM TEST COMPLETED SUCCESSFULLY!")
            print("✅ Complete workflow from ticket creation to user viewing admin response works correctly.")
        else:
            print("\n⚠️  SUPPORT SYSTEM TEST COMPLETED WITH ISSUES")
            print("❌ Some parts of the workflow failed. Check details above.")
            
    except KeyboardInterrupt:
        print("\n⚠️  Test interrupted by user")
    except Exception as e:
        print(f"\n💥 Test failed with exception: {str(e)}")

if __name__ == "__main__":
    main()