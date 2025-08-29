#!/usr/bin/env python3
"""
Backend API Testing for Subscription Management System
Tests all CRUD operations, statistics, and upcoming renewals endpoints
"""

import requests
import json
from datetime import datetime, date, timedelta
import uuid

# Configuration
BASE_URL = "https://terroniaus.it/api" 
HEADERS = {"Content-Type": "application/json"}

class SubscriptionTester:
    def __init__(self):
        self.created_subscriptions = []
        self.test_results = {
            "crud_operations": {"passed": 0, "failed": 0, "errors": []},
            "statistics": {"passed": 0, "failed": 0, "errors": []},
            "upcoming_renewals": {"passed": 0, "failed": 0, "errors": []}
        }

    def log_result(self, category, test_name, success, error_msg=None):
        """Log test results"""
        if success:
            self.test_results[category]["passed"] += 1
            print(f"✅ {test_name}")
        else:
            self.test_results[category]["failed"] += 1
            self.test_results[category]["errors"].append(f"{test_name}: {error_msg}")
            print(f"❌ {test_name}: {error_msg}")

    def test_create_subscription(self):
        """Test POST /api/abbonamenti - Create new subscription"""
        print("\n=== Testing Create Subscription ===")
        
        # Test data with different scenarios
        test_subscriptions = [
            {
                "nome": "Netflix Premium",
                "prezzo": 15.99,
                "data_prossimo_rinnovo": (date.today() + timedelta(days=5)).isoformat(),
                "tipo_rinnovo": "mensile",
                "categoria": "streaming",
                "descrizione": "Piano famiglia Netflix",
                "metodo_pagamento": "carta_credito",
                "si_rinnova": True
            },
            {
                "nome": "Adobe Creative Suite",
                "prezzo": 59.99,
                "data_prossimo_rinnovo": (date.today() + timedelta(days=30)).isoformat(),
                "tipo_rinnovo": "mensile",
                "categoria": "software",
                "descrizione": "Suite completa Adobe",
                "metodo_pagamento": "paypal",
                "si_rinnova": True
            },
            {
                "nome": "Spotify Premium",
                "prezzo": 119.88,
                "data_prossimo_rinnovo": (date.today() + timedelta(days=365)).isoformat(),
                "tipo_rinnovo": "annuale",
                "categoria": "musica",
                "descrizione": "Piano annuale Spotify",
                "metodo_pagamento": "carta_debito",
                "si_rinnova": True
            },
            {
                "nome": "Gym Membership",
                "prezzo": 45.00,
                "data_prossimo_rinnovo": (date.today() + timedelta(days=2)).isoformat(),
                "tipo_rinnovo": "mensile",
                "categoria": "fitness",
                "descrizione": "Abbonamento palestra",
                "metodo_pagamento": "bonifico",
                "si_rinnova": False  # Test non-renewing subscription
            },
            {
                "nome": "Custom Service",
                "prezzo": 25.00,
                "data_prossimo_rinnovo": (date.today() + timedelta(days=14)).isoformat(),
                "tipo_rinnovo": "personalizzato",
                "giorni_personalizzati": 14,
                "categoria": "altro",
                "descrizione": "Servizio personalizzato ogni 14 giorni",
                "metodo_pagamento": "altro",
                "si_rinnova": True
            }
        ]

        for i, sub_data in enumerate(test_subscriptions):
            try:
                response = requests.post(f"{BASE_URL}/abbonamenti", json=sub_data, headers=HEADERS)
                
                if response.status_code == 200:
                    subscription = response.json()
                    self.created_subscriptions.append(subscription["id"])
                    
                    # Verify all fields are present and correct
                    required_fields = ["id", "nome", "prezzo", "data_prossimo_rinnovo", "tipo_rinnovo", 
                                     "categoria", "metodo_pagamento", "si_rinnova", "attivo", "created_at"]
                    
                    missing_fields = [field for field in required_fields if field not in subscription]
                    if missing_fields:
                        self.log_result("crud_operations", f"Create subscription {i+1} - field validation", 
                                      False, f"Missing fields: {missing_fields}")
                    else:
                        # Verify data integrity
                        if (subscription["nome"] == sub_data["nome"] and 
                            subscription["prezzo"] == sub_data["prezzo"] and
                            subscription["si_rinnova"] == sub_data["si_rinnova"]):
                            self.log_result("crud_operations", f"Create subscription {i+1}", True)
                        else:
                            self.log_result("crud_operations", f"Create subscription {i+1} - data integrity", 
                                          False, "Response data doesn't match input")
                else:
                    self.log_result("crud_operations", f"Create subscription {i+1}", 
                                  False, f"HTTP {response.status_code}: {response.text}")
                    
            except Exception as e:
                self.log_result("crud_operations", f"Create subscription {i+1}", False, str(e))

    def test_get_all_subscriptions(self):
        """Test GET /api/abbonamenti - Get all active subscriptions"""
        print("\n=== Testing Get All Subscriptions ===")
        
        try:
            response = requests.get(f"{BASE_URL}/abbonamenti", headers=HEADERS)
            
            if response.status_code == 200:
                subscriptions = response.json()
                
                if isinstance(subscriptions, list):
                    # Verify we have at least the subscriptions we created
                    if len(subscriptions) >= len(self.created_subscriptions):
                        # Check that all returned subscriptions have required fields
                        valid_subs = True
                        for sub in subscriptions:
                            if not all(field in sub for field in ["id", "nome", "prezzo", "attivo"]):
                                valid_subs = False
                                break
                        
                        if valid_subs:
                            self.log_result("crud_operations", "Get all subscriptions", True)
                        else:
                            self.log_result("crud_operations", "Get all subscriptions - field validation", 
                                          False, "Some subscriptions missing required fields")
                    else:
                        self.log_result("crud_operations", "Get all subscriptions - count", 
                                      False, f"Expected at least {len(self.created_subscriptions)} subscriptions, got {len(subscriptions)}")
                else:
                    self.log_result("crud_operations", "Get all subscriptions - format", 
                                  False, "Response is not a list")
            else:
                self.log_result("crud_operations", "Get all subscriptions", 
                              False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("crud_operations", "Get all subscriptions", False, str(e))

    def test_get_specific_subscription(self):
        """Test GET /api/abbonamenti/{id} - Get specific subscription"""
        print("\n=== Testing Get Specific Subscription ===")
        
        if not self.created_subscriptions:
            self.log_result("crud_operations", "Get specific subscription", 
                          False, "No subscriptions created to test with")
            return

        # Test with valid ID
        try:
            sub_id = self.created_subscriptions[0]
            response = requests.get(f"{BASE_URL}/abbonamenti/{sub_id}", headers=HEADERS)
            
            if response.status_code == 200:
                subscription = response.json()
                if subscription.get("id") == sub_id:
                    self.log_result("crud_operations", "Get specific subscription - valid ID", True)
                else:
                    self.log_result("crud_operations", "Get specific subscription - ID mismatch", 
                                  False, "Returned subscription ID doesn't match requested")
            else:
                self.log_result("crud_operations", "Get specific subscription - valid ID", 
                              False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("crud_operations", "Get specific subscription - valid ID", False, str(e))

        # Test with invalid ID
        try:
            invalid_id = str(uuid.uuid4())
            response = requests.get(f"{BASE_URL}/abbonamenti/{invalid_id}", headers=HEADERS)
            
            if response.status_code == 404:
                self.log_result("crud_operations", "Get specific subscription - invalid ID", True)
            else:
                self.log_result("crud_operations", "Get specific subscription - invalid ID", 
                              False, f"Expected 404, got {response.status_code}")
                
        except Exception as e:
            self.log_result("crud_operations", "Get specific subscription - invalid ID", False, str(e))

    def test_update_subscription(self):
        """Test PUT /api/abbonamenti/{id} - Update subscription"""
        print("\n=== Testing Update Subscription ===")
        
        if not self.created_subscriptions:
            self.log_result("crud_operations", "Update subscription", 
                          False, "No subscriptions created to test with")
            return

        try:
            sub_id = self.created_subscriptions[0]
            update_data = {
                "nome": "Netflix Premium Updated",
                "prezzo": 17.99,
                "descrizione": "Updated description"
            }
            
            response = requests.put(f"{BASE_URL}/abbonamenti/{sub_id}", json=update_data, headers=HEADERS)
            
            if response.status_code == 200:
                updated_sub = response.json()
                
                # Verify updates were applied
                if (updated_sub.get("nome") == update_data["nome"] and 
                    updated_sub.get("prezzo") == update_data["prezzo"] and
                    updated_sub.get("descrizione") == update_data["descrizione"]):
                    self.log_result("crud_operations", "Update subscription", True)
                else:
                    self.log_result("crud_operations", "Update subscription - data verification", 
                                  False, "Updated data doesn't match input")
            else:
                self.log_result("crud_operations", "Update subscription", 
                              False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("crud_operations", "Update subscription", False, str(e))

    def test_delete_subscription(self):
        """Test DELETE /api/abbonamenti/{id} - Soft delete subscription"""
        print("\n=== Testing Delete Subscription ===")
        
        if not self.created_subscriptions:
            self.log_result("crud_operations", "Delete subscription", 
                          False, "No subscriptions created to test with")
            return

        try:
            # Use the last created subscription for deletion
            sub_id = self.created_subscriptions[-1]
            response = requests.delete(f"{BASE_URL}/abbonamenti/{sub_id}", headers=HEADERS)
            
            if response.status_code == 200:
                # Verify it's a soft delete - subscription should not appear in active list
                get_response = requests.get(f"{BASE_URL}/abbonamenti/{sub_id}", headers=HEADERS)
                if get_response.status_code == 404:
                    self.log_result("crud_operations", "Delete subscription - soft delete verification", True)
                else:
                    self.log_result("crud_operations", "Delete subscription - soft delete verification", 
                                  False, "Subscription still accessible after deletion")
                
                self.log_result("crud_operations", "Delete subscription", True)
            else:
                self.log_result("crud_operations", "Delete subscription", 
                              False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("crud_operations", "Delete subscription", False, str(e))

    def test_statistics_api(self):
        """Test GET /api/statistiche - Statistics calculation"""
        print("\n=== Testing Statistics API ===")
        
        try:
            response = requests.get(f"{BASE_URL}/statistiche", headers=HEADERS)
            
            if response.status_code == 200:
                stats = response.json()
                
                # Verify required fields are present
                required_fields = ["totale_abbonamenti", "spesa_mensile_totale", "spesa_annuale_totale", 
                                 "per_categoria", "prossimi_rinnovi_7_giorni"]
                
                missing_fields = [field for field in required_fields if field not in stats]
                if missing_fields:
                    self.log_result("statistics", "Statistics API - field validation", 
                                  False, f"Missing fields: {missing_fields}")
                else:
                    # Verify data types and logic
                    valid_stats = True
                    errors = []
                    
                    if not isinstance(stats["totale_abbonamenti"], int) or stats["totale_abbonamenti"] < 0:
                        valid_stats = False
                        errors.append("Invalid totale_abbonamenti")
                    
                    if not isinstance(stats["spesa_mensile_totale"], (int, float)) or stats["spesa_mensile_totale"] < 0:
                        valid_stats = False
                        errors.append("Invalid spesa_mensile_totale")
                    
                    if not isinstance(stats["spesa_annuale_totale"], (int, float)) or stats["spesa_annuale_totale"] < 0:
                        valid_stats = False
                        errors.append("Invalid spesa_annuale_totale")
                    
                    if not isinstance(stats["per_categoria"], dict):
                        valid_stats = False
                        errors.append("Invalid per_categoria format")
                    
                    if not isinstance(stats["prossimi_rinnovi_7_giorni"], int) or stats["prossimi_rinnovi_7_giorni"] < 0:
                        valid_stats = False
                        errors.append("Invalid prossimi_rinnovi_7_giorni")
                    
                    # Verify annual cost is roughly 12x monthly (allowing for rounding)
                    monthly = stats["spesa_mensile_totale"]
                    annual = stats["spesa_annuale_totale"]
                    if monthly > 0 and abs(annual - (monthly * 12)) > 1:  # Allow 1 euro tolerance for rounding
                        valid_stats = False
                        errors.append(f"Annual cost ({annual}) doesn't match monthly*12 ({monthly*12})")
                    
                    if valid_stats:
                        self.log_result("statistics", "Statistics API", True)
                    else:
                        self.log_result("statistics", "Statistics API - data validation", 
                                      False, "; ".join(errors))
            else:
                self.log_result("statistics", "Statistics API", 
                              False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("statistics", "Statistics API", False, str(e))

    def test_upcoming_renewals(self):
        """Test GET /api/abbonamenti/prossimi-rinnovi/{giorni} - Upcoming renewals"""
        print("\n=== Testing Upcoming Renewals API ===")
        
        # Test different day ranges
        test_days = [1, 7, 30]
        
        for days in test_days:
            try:
                response = requests.get(f"{BASE_URL}/abbonamenti/prossimi-rinnovi/{days}", headers=HEADERS)
                
                if response.status_code == 200:
                    renewals = response.json()
                    
                    if isinstance(renewals, list):
                        # Verify all returned subscriptions have renewal dates within the specified range
                        valid_renewals = True
                        today = date.today()
                        limit_date = today + timedelta(days=days)
                        
                        for renewal in renewals:
                            if "data_prossimo_rinnovo" in renewal:
                                try:
                                    # Handle both date string and date object formats
                                    renewal_date_str = renewal["data_prossimo_rinnovo"]
                                    if isinstance(renewal_date_str, str):
                                        renewal_date = datetime.fromisoformat(renewal_date_str.replace('Z', '+00:00')).date()
                                    else:
                                        renewal_date = renewal_date_str
                                    
                                    if renewal_date > limit_date:
                                        valid_renewals = False
                                        break
                                except Exception as date_error:
                                    valid_renewals = False
                                    break
                        
                        if valid_renewals:
                            self.log_result("upcoming_renewals", f"Upcoming renewals - {days} days", True)
                        else:
                            self.log_result("upcoming_renewals", f"Upcoming renewals - {days} days - date validation", 
                                          False, "Some renewals outside specified date range")
                    else:
                        self.log_result("upcoming_renewals", f"Upcoming renewals - {days} days - format", 
                                      False, "Response is not a list")
                else:
                    self.log_result("upcoming_renewals", f"Upcoming renewals - {days} days", 
                                  False, f"HTTP {response.status_code}: {response.text}")
                    
            except Exception as e:
                self.log_result("upcoming_renewals", f"Upcoming renewals - {days} days", False, str(e))

    def test_enum_values(self):
        """Test that all enum values work correctly"""
        print("\n=== Testing Enum Values ===")
        
        # Test all enum combinations
        enum_test_data = {
            "nome": "Enum Test Subscription",
            "prezzo": 10.00,
            "data_prossimo_rinnovo": (date.today() + timedelta(days=30)).isoformat(),
            "tipo_rinnovo": "trimestrale",  # Test different renewal type
            "categoria": "gaming",  # Test different category
            "descrizione": "Testing enum values",
            "metodo_pagamento": "paypal",  # Test different payment method
            "si_rinnova": True
        }
        
        try:
            response = requests.post(f"{BASE_URL}/abbonamenti", json=enum_test_data, headers=HEADERS)
            
            if response.status_code == 200:
                subscription = response.json()
                self.created_subscriptions.append(subscription["id"])
                
                # Verify enum values are preserved
                if (subscription.get("tipo_rinnovo") == enum_test_data["tipo_rinnovo"] and
                    subscription.get("categoria") == enum_test_data["categoria"] and
                    subscription.get("metodo_pagamento") == enum_test_data["metodo_pagamento"]):
                    self.log_result("crud_operations", "Enum values test", True)
                else:
                    self.log_result("crud_operations", "Enum values test", 
                                  False, "Enum values not preserved correctly")
            else:
                self.log_result("crud_operations", "Enum values test", 
                              False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("crud_operations", "Enum values test", False, str(e))

    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting Backend API Tests for Subscription Management System")
        print(f"Testing against: {BASE_URL}")
        print("=" * 80)
        
        # Test CRUD operations (high priority)
        self.test_create_subscription()
        self.test_get_all_subscriptions()
        self.test_get_specific_subscription()
        self.test_update_subscription()
        self.test_enum_values()
        self.test_delete_subscription()
        
        # Test Statistics API (high priority)
        self.test_statistics_api()
        
        # Test Upcoming Renewals API (medium priority)
        self.test_upcoming_renewals()
        
        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print test results summary"""
        print("\n" + "=" * 80)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 80)
        
        total_passed = 0
        total_failed = 0
        
        for category, results in self.test_results.items():
            passed = results["passed"]
            failed = results["failed"]
            total_passed += passed
            total_failed += failed
            
            status = "✅ PASS" if failed == 0 else "❌ FAIL"
            print(f"{category.upper().replace('_', ' ')}: {status} ({passed} passed, {failed} failed)")
            
            if results["errors"]:
                for error in results["errors"]:
                    print(f"  ❌ {error}")
        
        print("-" * 80)
        overall_status = "✅ ALL TESTS PASSED" if total_failed == 0 else f"❌ {total_failed} TESTS FAILED"
        print(f"OVERALL: {overall_status} ({total_passed} passed, {total_failed} failed)")
        print("=" * 80)

if __name__ == "__main__":
    tester = SubscriptionTester()
    tester.run_all_tests()